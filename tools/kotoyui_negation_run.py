"""主な述語に直接付く否定で、完了の誤った記録を防げるか（研究担当 #1089、測る側の claude、開発用）。

  python tools/kotoyui_negation_run.py --out 出力.json [--words 語.json]

入口から表へ v0.2 を、否定を見ない読み（neg=False、v0.1 と同じ判定）と見る読み（neg=True）で比べる。
文: 415 節の S1〜S5 と、対照 2 つ（物は {物}、人は {人}。実際の語は --words の 物・人）。
  C1 「{物}をなくさないよう、2日目に金庫へ移しました。」（否定は なくす 側。実際に移した）
  C2 「{人}は{物}を移したとは報告しませんでした。」（否定は 報告 側。移動の有無は不明）
写し: 各文を独立な表に、種類「移動」・ID R1 を手で渡して入れる（文ごと）。加えて S1〜S5 を 1 つの表へ順に入れる写し（415 節と同じ）。
採点の期待（部品へは渡さない）: 記録に成るべき文は S1 だけ（C1 は実際に移したが、物が なくす 側に掛かれば取れない。その時は否定とは別の欠けとして数える）。
手で置いた値: 例の文、種類と ID。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49_place_ledger as PL  # noqa: E402

VERSION = "否定の比べの読み出し v0.1"
LINES = {
    "S1": "2日目に{物}を金庫へ移しました。",
    "S2": "2日目に{物}を金庫へ移そうと思います。",
    "S3": "2日目に{物}を金庫へは移しませんでした。",
    "S4": "{人}は『2日目に{物}を金庫へ移した』と報告しました。",
    "S5": "司書は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。",
    "C1": "{物}をなくさないよう、2日目に金庫へ移しました。",
    "C2": "{人}は{物}を移したとは報告しませんでした。",
}
SHOULD = {"S1": True, "S2": False, "S3": False, "S4": False, "S5": False, "C1": True, "C2": False}


def put(L, rid, r, k):
    lack = [f for f in ("物", "先", "日") if r[f] in (None, "")] + ([] if r["実行"] else ["実行"])
    if lack:
        return dict(文=k, 結果="保留", 足りない=lack)
    L.move(rid, r["物"], r["元"], r["先"], r["日"], k)
    return dict(文=k, 結果="記録", ID=rid)


def run(n, parse):
    sym = {n["物"]: "物A", n["人"]: "人物A"}

    def um(x):
        if not isinstance(x, str):
            return x
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            x = x.replace(real, s)
        return x

    def deep(x):
        if isinstance(x, dict):
            return {k: deep(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [deep(v) for v in x]
        return um(x)
    toks = {k: parse(s.format(物=n["物"], 人=n["人"])) for k, s in LINES.items()}
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION], 読み={})
    for mode, neg in (("否定を見ない", False), ("否定を見る", True)):
        each, rec = {}, 0
        for k, t in toks.items():
            r = LE.read(t, neg=neg)
            st = put(PL.PlaceLedger(), "R1", r, k)
            ok = (st["結果"] == "記録") == SHOULD[k]
            each[k] = deep(dict(読み={f: r[f] for f in ("主な述語", "実行", "否定", "物", "先", "日")}, 表=st, 期待=("記録" if SHOULD[k] else "記録しない"), 合った=ok))
            rec += st["結果"] == "記録"
        L = PL.PlaceLedger()
        seq = [put(L, "R%d" % i, LE.read(toks[k], neg=neg), k) for i, k in enumerate(("S1", "S2", "S3", "S4", "S5"), 1)]
        res["読み"][mode] = dict(文ごと=each, 文ごとの記録数=rec,
                                 誤った記録=sorted(k for k, v in each.items() if v["表"]["結果"] == "記録" and not SHOULD[k]),
                                 落とした記録=sorted(k for k, v in each.items() if v["表"]["結果"] != "記録" and SHOULD[k]),
                                 一続き=deep(dict(段=seq, 件数=L.count())))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 人} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = {"物": "物A", "人": "人物A"}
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
    for mode, v in res["読み"].items():
        for k, x in v["文ごと"].items():
            o.write((json.dumps(dict(読み方=mode, 文=k, **x), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(読み方=mode, 文ごとの記録数=v["文ごとの記録数"], 誤った記録=v["誤った記録"], 落とした記録=v["落とした記録"], 一続き=v["一続き"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
