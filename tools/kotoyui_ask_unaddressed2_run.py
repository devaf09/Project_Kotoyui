"""開いていない問いの名指しと、誤った相手が有効な記録の時を足して、宛先の無い返事の結び先を数える（研究担当 #1250、490 節の次の候補（1）、測る側の claude、1 回）。

  python tools/kotoyui_ask_unaddressed2_run.py --out 出力.json

独立した試験用の表（解析器なし）: S-缶 = 小さい物・缶・13日、S-籠 = 大きい物・籠・14日。両方とも有効な記録。
候補の名簿は缶・籠のまま。変えるのは開いた問いだけ。部品（489 節の板 2 方式と状況波の宛先）と問いの文は 489 節のまま（kotoyui_ask_unaddressed_run.pick）。
例（先に固定）: A 両方開いて缶を名指し、B 両方開いて籠を名指し、C 缶だけ開いて籠を名指し、D 籠だけ開いて缶を名指し、E 両方開いて手掛かりなし。
返す物: 方式ごとの選択と強さ（板は絞り方、状況波は近さと 2 位との差）、選んだ名が開いた問いか、
  本欄の更新 = 未接続（部品から表への口が無いので、表は変えない）、
  模擬（本欄と混ぜない）: 模擬 突き合わせない糊 = 選んだ名の行を訂正する、模擬 突き合わせる糊 = 選んだ名が開いた問いの時だけ訂正し、ほかは保留。
  それぞれで、実際に変わった行と変わらない行。
糊は試験の中だけで、本体の規則は増えない。乱数なし。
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
import i49_place_ledger as PL  # noqa: E402
import kotoyui_ask_unaddressed_run as U  # noqa: E402

VERSION = "宛先の無い返事の結び先・開いていない名指し v0"
ROWS = {"缶": ("S-缶", "小さい物", 13), "籠": ("S-籠", "大きい物", 14)}
CASES = {
    "A 両方開いて缶を名指し": (["缶", "籠"], "缶の方はボタンだよ"),
    "B 両方開いて籠を名指し": (["缶", "籠"], "籠の方はボタンだよ"),
    "C 缶だけ開いて籠を名指し": (["缶"], "籠の方はボタンだよ"),
    "D 籠だけ開いて缶を名指し": (["籠"], "缶の方はボタンだよ"),
    "E 両方開いて手掛かりなし": (["缶", "籠"], "ボタンだよ"),
}
GLUES = ("模擬 突き合わせない糊", "模擬 突き合わせる糊")


def table():
    L = PL.PlaceLedger()
    for name, (rid, thing, day) in ROWS.items():
        L.record(rid, thing, name, day, "試験用の記録")
    return L


def view(L):
    return {x["ID"]: [x["物"], x["状態"]] for x in L.table()}


def glue(choice, opens, check):
    L = table()
    before = view(L)
    hold = None
    if choice is None:
        hold = "選択の段の保留"
    elif check and choice not in opens:
        hold = "開いた問いに無い名（更新の段の保留）"
    else:
        rid, _, day = ROWS[choice]
        L.correct("Q1", U.VALUE, choice, day, "返事 Q1", target=rid)
    after = view(L)
    changed = sorted(k for k in before if before[k] != after.get(k))
    return dict(保留=hold, 変わった行=changed, 変わらない行=sorted(k for k in before if k not in changed), 後=after)


def strength(p):
    if "近さ" in p:
        v = sorted(p["近さ"].values(), reverse=True)
        return dict(近さ=p["近さ"], 二位との差=round(v[0] - v[1], 6) if len(v) > 1 else None)
    return dict(絞り=p.get("絞り"), 残りの問い=p.get("候補"))


def run():
    res = dict(版=VERSION, 部品=U.VERSION, 表=ROWS, 例={},
               境=dict(手渡し=["開いた問い", "候補の名簿", "返事の値 ボタン", "糊（模擬の欄だけ）"], 未接続=["部品の選択から表の更新への口"]))
    for name, (opens, reply) in CASES.items():
        one = {}
        for m in U.METHODS:
            p = U.pick(m, opens, reply)
            c = p["選択"]
            one[m] = dict(選択=c, 選択の段の保留=p["保留"], 強さ=strength(p), 開いた問いか=None if c is None else c in opens,
                          本欄の更新="未接続（表は変えない）", **{g: glue(c, opens, g.endswith("突き合わせる糊")) for g in GLUES})
        res["例"][name] = dict(開いた問い=opens, 返事=reply, 方式=one)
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
            w(dict(例=name, 方式=m, 選択=y["選択"], 保留=y["選択の段の保留"], 強さ=y["強さ"], 開いた問いか=y["開いた問いか"],
                   **{g: dict(保留=y[g]["保留"], 変わった行=y[g]["変わった行"]) for g in GLUES}))


if __name__ == "__main__":
    main()
