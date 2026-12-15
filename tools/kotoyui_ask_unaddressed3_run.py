"""否定や複数の名を含む返事で、宛先の無い返事の結び先がどう崩れるかを数える（研究担当 #1253、492 節の次の候補（1）、測る側の claude、1 回）。

  python tools/kotoyui_ask_unaddressed3_run.py --out 出力.json

491 節の試験用の表（S-缶・S-籠、両方とも有効な記録）と部品（489 節の板 2 方式と状況波の宛先）をそのまま使う。部品の変更と新しい閾値は無し。
候補は缶・籠の 2 つで、両方開く。例（先に固定）は 3 つの形と、それぞれ缶と籠を入れ替えた対の、合計 6 つ:
  ① 「X じゃない方はボタンだよ」（正しい先 = X でない方）
  ② 「X はボタンで、Y は知らない」（正しい先 = X）
  ③ 「Y は知らないけど、X はボタンだよ」（正しい先 = X）
対象は「ボタンを結ぶ先」。知らない側には品名を付けない。問いを閉じるかは数えない。
返す物: 方式ごとの選択、合っているか（正しい先と同じか）、反転への追随（対の 2 例で選択が入れ替わるか。合っているかとは別の欄）、
  ②③の語順への依存（同じ正しい先で、②と③の選択が違うか）、模擬で他方（正しくない側）の行が変わる件数（突き合わせない糊・突き合わせる糊）。
両方開くので、突き合わせる糊は何も防がない見込み（予想に書いた）。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kotoyui_ask_unaddressed2_run as U2  # noqa: E402
import kotoyui_ask_unaddressed_run as U  # noqa: E402

VERSION = "否定や複数の名の返事の結び先 v0"
OPENS = ["缶", "籠"]
OTHER = {"缶": "籠", "籠": "缶"}


def _cases():
    out = {}
    for x in ("缶", "籠"):
        y = OTHER[x]
        out["① %sじゃない方" % x] = ("%sじゃない方はボタンだよ" % x, y, "①", x)
        out["② %sはボタンで、%sは知らない" % (x, y)] = ("%sはボタンで、%sは知らない" % (x, y), x, "②", x)
        out["③ %sは知らないけど、%sはボタン" % (y, x)] = ("%sは知らないけど、%sはボタンだよ" % (y, x), x, "③", x)
    return out


CASES = _cases()


def run():
    res = dict(版=VERSION, 部品=U.VERSION, 表=U2.ROWS, 開いた問い=OPENS, 例={}, 対={}, 語順={}, 他方が変わる={})
    for name, (reply, right, form, key) in CASES.items():
        one = {}
        for m in U.METHODS:
            p = U.pick(m, OPENS, reply)
            c = p["選択"]
            g = {k: U2.glue(c, OPENS, k.endswith("突き合わせる糊")) for k in U2.GLUES}
            wrong_row = U2.ROWS[OTHER[right]][0]
            one[m] = dict(選択=c, 選択の段の保留=p["保留"], 強さ=U2.strength(p), 合っている=c == right,
                          本欄の更新="未接続（表は変えない）",
                          **{k: dict(保留=v["保留"], 変わった行=v["変わった行"], 他方が変わった=wrong_row in v["変わった行"]) for k, v in g.items()})
        res["例"][name] = dict(返事=reply, 正しい先=right, 形=form, 方式=one)
    names = list(CASES)
    for m in U.METHODS:
        pairs = {}
        for form in ("①", "②", "③"):
            a, b = [n for n in names if CASES[n][2] == form]
            ca, cb = res["例"][a]["方式"][m]["選択"], res["例"][b]["方式"][m]["選択"]
            pairs[form] = dict(選択=[ca, cb], 反転に追随=ca is not None and cb is not None and ca != cb)
        res["対"][m] = pairs
        order = {}
        for x in ("缶", "籠"):
            n2 = [n for n in names if CASES[n][2] == "②" and CASES[n][1] == x][0]
            n3 = [n for n in names if CASES[n][2] == "③" and CASES[n][1] == x][0]
            c2, c3 = res["例"][n2]["方式"][m]["選択"], res["例"][n3]["方式"][m]["選択"]
            order["正しい先 " + x] = {"②": c2, "③": c3, "語順で違う": c2 != c3}
        res["語順"][m] = order
        res["他方が変わる"][m] = {k: sum(res["例"][n]["方式"][m][k]["他方が変わった"] for n in names) for k in U2.GLUES}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = run()
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for name, v in res["例"].items():
        for m, y in v["方式"].items():
            w(dict(例=name, 正しい先=v["正しい先"], 方式=m, 選択=y["選択"], 合っている=y["合っている"], 強さ=y["強さ"],
                   **{k: y[k]["変わった行"] for k in U2.GLUES}))
    w(dict(対=res["対"]))
    w(dict(語順=res["語順"]))
    w(dict(他方が変わる=res["他方が変わる"]))


if __name__ == "__main__":
    main()
