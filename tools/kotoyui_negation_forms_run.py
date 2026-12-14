"""否定の言い方を広げて、入口から表へ v0.2 の否定の決まりの効く範囲を見る（研究担当 #1092、測る側の claude、開発用）。部品は変えない。

  python tools/kotoyui_negation_forms_run.py --out 出力.json [--words 語.json]

文（物は {物}、実際の語は --words の 物。先は「金庫」）。各文を独立な表に、種類「移動」・ID R1 を手で渡して入れる。
  A1 肯定           「2日目に{物}を金庫へ移しました。」
  A2 別の否定の完了  「{物}を壊さず、2日目に{物}を金庫へ移しました。」
  N1 移さなかった     「2日目に{物}を金庫へ移さなかった。」
  N2 移していない     「2日目に{物}を金庫へ移していない。」
  N3 移せなかった     「2日目に{物}を金庫へ移せなかった。」
  N4 移したわけではない「2日目に{物}を金庫へ移したわけではない。」
  N5 移さずに置いた   「2日目に{物}を金庫へ移さずに置いた。」（移動は記録しない。置く は別の行為）
文ごとに: 根（頭の述語）、入口の主な述語、文の中の否定の助動詞と、それが付く語、実行の判定（否定を見ない・見る）、物・先・日の欠け、表への記録。
採点の期待（部品へは渡さない）: 移動として記録すべきは A1・A2 だけ。
手で置いた値: 例の文、種類と ID、期待の表。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49_place_ledger as PL  # noqa: E402
import kotoyui_negation_run as N  # noqa: E402

VERSION = "否定の言い方の読み出し v0.1"
LINES = {
    "A1": "2日目に{物}を金庫へ移しました。",
    "A2": "{物}を壊さず、2日目に{物}を金庫へ移しました。",
    "N1": "2日目に{物}を金庫へ移さなかった。",
    "N2": "2日目に{物}を金庫へ移していない。",
    "N3": "2日目に{物}を金庫へ移せなかった。",
    "N4": "2日目に{物}を金庫へ移したわけではない。",
    "N5": "2日目に{物}を金庫へ移さずに置いた。",
}
SHOULD = {"A1": True, "A2": True, "N1": False, "N2": False, "N3": False, "N4": False, "N5": False}


def run(n, parse):
    sym = {n["物"]: "物A"}

    def um(x):
        if not isinstance(x, str):
            return x
        for real, s in sym.items():
            x = x.replace(real, s)
        return x

    def deep(x):
        if isinstance(x, dict):
            return {k: deep(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [deep(v) for v in x]
        return um(x)
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION], 文={})
    for k, s in LINES.items():
        toks = parse(s.format(物=n["物"]))
        by = {t[0]: t for t in toks}
        root = next((t for t in toks if t[3] == 0), None)
        negs = [dict(語=t[5], 見出し=t[1], 付く語=by[t[3]][1] if t[3] in by else None, 付き方=t[4])
                for t in toks if t[1] in LE.NEG or t[1] == "ず"]
        row = dict(解析=[[t[0], t[5], t[1], t[2], t[3], t[4]] for t in toks], 根=root[1] if root else None, 文の中の否定=negs, 期待=("記録" if SHOULD[k] else "記録しない"))
        for mode, neg in (("否定を見ない", False), ("否定を見る", True)):
            r = LE.read(toks, neg=neg)
            st = N.put(PL.PlaceLedger(), "R1", r, k)
            row[mode] = dict(読み={f: r[f] for f in ("主な述語", "実行", "否定", "物", "先", "日")}, 表=st,
                             合った=(st["結果"] == "記録") == SHOULD[k])
        res["文"][k] = deep(row)
    for mode in ("否定を見ない", "否定を見る"):
        res[mode] = dict(誤った記録=sorted(k for k, v in res["文"].items() if v[mode]["表"]["結果"] == "記録" and not SHOULD[k]),
                         落とした記録=sorted(k for k, v in res["文"].items() if v[mode]["表"]["結果"] != "記録" and SHOULD[k]))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = {"物": "物A"}
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            n.update({k: v for k, v in json.load(f).items() if k in n})
    import kotoyui_parser as KP
    res = run(n, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, LE.VERSION, sha)).encode("utf-8"))
    for k, v in res["文"].items():
        o.write((json.dumps(dict(文=k, 解析=[(t[0], t[1], t[3], t[4], t[5]) for t in v["解析"]]), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(文=k, 根=v["根"], 文の中の否定=v["文の中の否定"], 期待=v["期待"], 否定を見ない=v["否定を見ない"], 否定を見る=v["否定を見る"]), ensure_ascii=False) + "\n").encode("utf-8"))
    for mode in ("否定を見ない", "否定を見る"):
        o.write((json.dumps({"読み方": mode, **res[mode]}, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
