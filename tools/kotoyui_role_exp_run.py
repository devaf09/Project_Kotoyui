"""役の経験 v0.1 の読み出し（研究担当 #1059、測る側の claude、開発用）。

  python tools/kotoyui_role_exp_run.py --out 出力.json [--words 語.json]

学習の組（問いと返事）: L1「いつ物Aを場所Cへ移しますか？」「三日後に移します。」 L2「どこに物Aを置きますか？」「3番場所Bに置きます。」
評価の文（別の語・別の文。時の欄で読み、役の経験を横に並べる）:
  E1「五日後に物Aを場所Cへ移します。」 E2「7番場所Bに物Aを置きます。」 E3「三日後に3番場所Bへ物Aを移します。」（同居）
比べる場合:
  未学習  確認なし。
  学習    L1, L2。
  重複    L1, L1, L2（同じ組の再生は 1 件）。
  反転    問いと返事の対応だけを入れ替えた試験用の組（「どこに物Aを置きますか？」「三日後に移します。」、「いつ物Aを場所Cへ移しますか？」「3番場所Bに置きます。」）。
  独立    学習に、別の語・別の文の確認を足す（「いつ手紙を封筒へ移しますか？」「十日後に移します。」、「どこに手紙を置きますか？」「5番場所Cに置きます。」）。
  同居    「いつ物Aを場所Cへ移しますか？」「三日後、3番場所Bへ移します。」と L2（同じ返事の 2 句は未確定に成るか）。
採点側（部品へは渡さない）: 評価の句の期待の役（五日・三日 を含む句は時、7番・3番 を含む句は場所）。
  支持の向き = 時の確認だけ在れば 時、場所の確認だけなら 場所、両方なら 両方、無ければ 無し。形の単位と全文の単位で別々に。
手で置いた値: 例の文、期待の表。部品の手置きの値は intervention/i49_role_exp.py。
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

VERSION = "役の経験の読み出し v0.1"
L1 = ("いつ{物}を{C}へ移しますか？", "三日後に移します。")
L2 = ("どこに{物}を置きますか？", "3番{B}に置きます。")
CASES = {
    "未学習": [],
    "学習": [L1, L2],
    "重複": [L1, L1, L2],
    "反転": [("どこに{物}を置きますか？", "三日後に移します。"), ("いつ{物}を{C}へ移しますか？", "3番{B}に置きます。")],
    "独立": [L1, L2, ("いつ手紙を封筒へ移しますか？", "十日後に移します。"), ("どこに手紙を置きますか？", "5番{C}に置きます。")],
    "同居": [("いつ{物}を{C}へ移しますか？", "三日後、3番{B}へ移します。"), L2],
}
EVAL = {"E1": "五日後に{物}を{C}へ移します。", "E2": "7番{B}に{物}を置きます。", "E3": "三日後に3番{B}へ{物}を移します。"}
EXPECT = {"E1": [("五日", "時")], "E2": [("7番", "場所")], "E3": [("三日", "時"), ("3番", "場所")]}


def fill(s, n):
    return s.format(物=n["物"], B=n["場所B"], C=n["場所C"])


def way(d):
    t, p = bool(d["時"]), bool(d["場所"])
    return "両方" if t and p else "時" if t else "場所" if p else "無し"


def run(n, parse):
    sym = {n[k]: k for k in ("物", "場所B", "場所C")}

    def um(t):
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            t = t.replace(real, s + ("A" if s == "物" else ""))
        return t
    ev = {k: TS.read_line(k, parse(fill(s, n)))["欄"] for k, s in EVAL.items()}
    res = dict(版=VERSION, 部品=RX.VERSION, 評価の句={k: [dict(句=um(s["句"]), 頭=um(s["頭"]), 候補=s["候補"], 合図=s["形の合図"]) for s in v] for k, v in ev.items()}, 場合={})
    for c, pairs in CASES.items():
        rx = RX.RoleExp()
        log = [rx.confirm(fill(q, n), parse(fill(q, n)), fill(a, n), parse(fill(a, n))) for q, a in pairs]
        rows = []
        for k, exp in EXPECT.items():
            for key, want in exp:
                hit = [s for s in ev[k] if key in s["句"]]
                if not hit:
                    rows.append(dict(文=k, 目印=key, 期待=want, 取りこぼし=True))
                    continue
                r = rx.read(hit[0])
                rows.append(dict(文=k, 目印=key, 期待=want, 取りこぼし=False, 句=um(r["句"]), 形の単位=[um(str(x)) for x in r["形の単位"]],
                                 形=r["形"], 全文=r["全文"], 形の向き=way(r["形"]), 全文の向き=way(r["全文"]), 未学習=r["未学習"]))
        res["場合"][c] = dict(確認=[dict(番号=x["番号"], 種類=x["種類"], 結果=x["結果"], 句=[um(y) for y in x.get("句", [])], 単位=[um(str(y)) for y in x.get("単位", [])]) for x in log], 評価=rows)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 場所B, 場所C} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = dict(物="物A", 場所B="場所B", 場所C="場所C")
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
    o.write((json.dumps(dict(評価の句=res["評価の句"]), ensure_ascii=False) + "\n").encode("utf-8"))
    for c, v in res["場合"].items():
        o.write((json.dumps(dict(場合=c, 確認=v["確認"]), ensure_ascii=False) + "\n").encode("utf-8"))
        for r in v["評価"]:
            o.write((json.dumps(dict(場合=c, **r), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
