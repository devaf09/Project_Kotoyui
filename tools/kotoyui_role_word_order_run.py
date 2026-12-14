"""役の経験: 返事の語順で場所の句の数が残るか（研究担当 #1062、測る側の claude、開発用）。

  python tools/kotoyui_role_word_order_run.py --out 出力.json [--words 語.json]

部品は変えない（役の経験 v0.1、時の欄 v0.2）。返事の語順だけを変えて、場所の確認の句・単位と、評価の句への支持を並べる。
学習の組（問いは同じ「どこに物Aを置きますか？」）:
  元の返事     「3番場所Bに置きます。」
  新しい語順   「物Aは3番場所Bに置きます。」
場合（それぞれ独立な RoleExp の写し）: 学習なし／元の学習／新しい語順の学習。
評価の文: F1「物Aは7番場所Bに置きます。」 F2「物Aは場所Bに置きます。」（余力の 1 文）。
各文について、解析の語の並び（見出し語・品詞・掛かり先・掛かり方・表層）を、伏せ語に直して残す。
採点側（部品へは渡さない）: 7番 を含む句・場所B を含む句の期待の役は場所。
手で置いた値: 例の文、期待の表。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import i49_role_exp as RX  # noqa: E402
import i49_time_slot as TS  # noqa: E402

VERSION = "語順の読み出し v0.1"
Q = "どこに{物}を置きますか？"
REPLY = {"元の返事": "3番{B}に置きます。", "新しい語順": "{物}は3番{B}に置きます。"}
CASES = {"学習なし": [], "元の学習": ["元の返事"], "新しい語順の学習": ["新しい語順"]}
EVAL = {"F1": "{物}は7番{B}に置きます。", "F2": "{物}は{B}に置きます。"}
EXPECT = {"F1": ("7番", "場所"), "F2": ("{B}", "場所")}


def fill(s, n):
    return s.format(物=n["物"], B=n["場所B"])


def way(d):
    t, p = bool(d["時"]), bool(d["場所"])
    return "両方" if t and p else "時" if t else "場所" if p else "無し"


def run(n, parse):
    sym = {n[k]: k for k in ("物", "場所B")}

    def um(t):
        t = str(t)
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            t = t.replace(real, s + ("A" if s == "物" else ""))
        return t

    def toks(s):
        return [[t[0], um(t[1]), t[2], t[3], t[4], um(t[5])] for t in parse(fill(s, n))]

    def slots(s):
        return [dict(句=um(x["句"]), 頭=um(x["頭"]), 候補=x["候補"], 合図=x["形の合図"], 数あり="数" in x["形の合図"])
                for x in TS.read_line("文", parse(fill(s, n)))["欄"]]
    res = dict(版=VERSION, 部品=RX.VERSION, 解析={}, 欄={}, 場合={})
    for k, s in list(REPLY.items()) + list(EVAL.items()):
        res["解析"][k] = toks(s)
        res["欄"][k] = slots(s)
    ev = {k: TS.read_line(k, parse(fill(s, n)))["欄"] for k, s in EVAL.items()}
    for c, names in CASES.items():
        rx = RX.RoleExp()
        log = [rx.confirm(fill(Q, n), parse(fill(Q, n)), fill(REPLY[m], n), parse(fill(REPLY[m], n))) for m in names]
        rows = []
        for k, (key, want) in EXPECT.items():
            key = fill(key, n)
            hit = [s for s in ev[k] if key in s["句"]]
            if not hit:
                rows.append(dict(文=k, 目印=um(key), 期待=want, 取りこぼし=True))
                continue
            r = rx.read(hit[0])
            rows.append(dict(文=k, 目印=um(key), 期待=want, 取りこぼし=False, 句=um(r["句"]), 形の単位=[um(x) for x in r["形の単位"]],
                             形=r["形"], 全文=r["全文"], 形の向き=way(r["形"]), 全文の向き=way(r["全文"]), 未学習=r["未学習"]))
        res["場合"][c] = dict(確認=[dict(番号=x["番号"], 種類=x["種類"], 結果=x["結果"], 句=[um(y) for y in x.get("句", [])],
                                       単位=[um(y) for y in x.get("単位", [])], 出典=um(x["返事"])) for x in log], 評価=rows)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 場所B} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = dict(物="物A", 場所B="場所B")
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            n.update({k: v for k, v in json.load(f).items() if k in n})
    import kotoyui_parser as KP
    res = run(n, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, RX.VERSION, sha)).encode("utf-8"))
    for k in res["解析"]:
        o.write((json.dumps(dict(文=k, 解析=res["解析"][k], 欄=res["欄"][k]), ensure_ascii=False) + "\n").encode("utf-8"))
    for c, v in res["場合"].items():
        o.write((json.dumps(dict(場合=c, 確認=v["確認"]), ensure_ascii=False) + "\n").encode("utf-8"))
        for r in v["評価"]:
            o.write((json.dumps(dict(場合=c, **r), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
