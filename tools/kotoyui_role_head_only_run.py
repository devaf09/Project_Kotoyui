"""役の経験: 形の単位と頭だけの単位の比べ（研究担当 #1065、測る側の claude、開発用、診断）。

  python tools/kotoyui_role_head_only_run.py --out 出力.json [--words 語.json]

部品は役の経験 v0.2（頭だけの単位を診断用の比べ役として足した）と時の欄 v0.2。答えは変えない。
確認は全部、手で書いた例の問いと返事の組から取る（手で渡した確認は無い）。
組 A（#1064 の例、物A・場所B は実際の語）:
  問い「どこに物Aを置きますか？」、元の返事「3番場所Bに置きます。」、新しい語順「物Aは3番場所Bに置きます。」
  時の組「いつ物Aを置きますか？」「三日後に置きます。」
  場合: 学習なし／元の学習／新しい語順の学習／両方の語順／時だけ。評価 F1「物Aは7番場所Bに置きます。」F2「物Aは場所Bに置きます。」
組 B（別の対照、伏せる語なし。同じ頭「先」で、数の有無も同じ 2 句）:
  時の組「いつ届きますか？」「三日先に届きます。」、場所の組「どこに置きますか？」「三歩先に置きます。」
  場合: 学習なし／時だけ／場所だけ／両方。評価 G1「五日先に届きます。」G2「五歩先に置きます。」G3「少し先に置きます。」
採点側（部品へは渡さない）: F1・F2・G2・G3 の句の期待は場所、G1 は時。G3 は「先」の句を見る。
支持の向き = 時の確認だけ在れば 時、場所の確認だけなら 場所、両方なら 両方、無ければ 無し。形・全文・頭だけで別々に。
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

VERSION = "頭だけの比べの読み出し v0.1"
QA = {"元": ("どこに{物}を置きますか？", "3番{B}に置きます。"), "新": ("どこに{物}を置きますか？", "{物}は3番{B}に置きます。"),
      "時A": ("いつ{物}を置きますか？", "三日後に置きます。"),
      "時B": ("いつ届きますか？", "三日先に届きます。"), "場所B": ("どこに置きますか？", "三歩先に置きます。")}
SETS = {
    "A": dict(場合={"学習なし": [], "元の学習": ["元"], "新しい語順の学習": ["新"], "両方の語順": ["元", "新"], "時だけ": ["時A"]},
              評価={"F1": ("{物}は7番{B}に置きます。", "7番", "場所"), "F2": ("{物}は{B}に置きます。", "{B}", "場所")}),
    "B": dict(場合={"学習なし": [], "時だけ": ["時B"], "場所だけ": ["場所B"], "両方": ["時B", "場所B"]},
              評価={"G1": ("五日先に届きます。", "五日", "時"), "G2": ("五歩先に置きます。", "五歩", "場所"), "G3": ("少し先に置きます。", "先", "場所")}),
}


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

    def slots(s):
        return TS.read_line("文", parse(fill(s, n)))["欄"]
    res = dict(版=VERSION, 部品=RX.VERSION, 組={})
    for g, st in SETS.items():
        out = dict(欄={}, 場合={})
        names = sorted({m for v in st["場合"].values() for m in v})
        for m in names:
            out["欄"]["返事 " + m] = [dict(句=um(x["句"]), 頭=um(x["頭"]), 候補=x["候補"], 合図=x["形の合図"]) for x in slots(QA[m][1])]
        ev = {}
        for k, (s, _, _) in st["評価"].items():
            ev[k] = slots(s)
            out["欄"][k] = [dict(句=um(x["句"]), 頭=um(x["頭"]), 候補=x["候補"], 合図=x["形の合図"]) for x in ev[k]]
        for c, ms in st["場合"].items():
            rx = RX.RoleExp()
            log = [rx.confirm(fill(QA[m][0], n), parse(fill(QA[m][0], n)), fill(QA[m][1], n), parse(fill(QA[m][1], n))) for m in ms]
            rows = []
            for k, (_, key, want) in st["評価"].items():
                key = fill(key, n)
                hit = [x for x in ev[k] if key in x["句"]]
                if not hit:
                    rows.append(dict(文=k, 目印=um(key), 期待=want, 取りこぼし=True))
                    continue
                r = rx.read(hit[0])
                rows.append(dict(文=k, 期待=want, 取りこぼし=False, 句=um(r["句"]), 形の単位=[um(x) for x in r["形の単位"]],
                                 形=way(r["形"]), 全文=way(r["全文"]), 頭だけ=way(r["頭だけ"]),
                                 出典=dict(形=r["形"], 全文=r["全文"], 頭だけ=r["頭だけ"])))
            out["場合"][c] = dict(確認=[dict(番号=x["番号"], 種類=x["種類"], 結果=x["結果"], 句=[um(y) for y in x.get("句", [])],
                                           単位=[um(y) for y in x.get("単位", [])], 出典="手で書いた例の組") for x in log], 評価=rows)
        res["組"][g] = out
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
    for g, v in res["組"].items():
        o.write((json.dumps(dict(組=g, 欄=v["欄"]), ensure_ascii=False) + "\n").encode("utf-8"))
        for c, w in v["場合"].items():
            o.write((json.dumps(dict(組=g, 場合=c, 確認=[(x["番号"], x["種類"], x["結果"], x["句"], x["単位"]) for x in w["確認"]]), ensure_ascii=False) + "\n").encode("utf-8"))
            for r in w["評価"]:
                o.write((json.dumps(dict(組=g, 場合=c, **r), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
