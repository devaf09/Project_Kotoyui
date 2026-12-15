"""崩れた形の新しい文を、要る情報が初めて抜けた段の物差しで数える（研究担当 #1238、483 節の次の（1）に（2）を含める、測る側の claude、1 回）。

  python tools/kotoyui_ask_loss_stage2_run.py --out 出力.json

材料（表の文・問い・原文どおりの欄・要る行と欄・正しい答え・段 0・手の判定）は、測る側が解析器に通す前にここへ書いて固定した。
組は 規則1〜3 だけ（記録の読みに 469 節の規則 1・2 と 477 節の規則 3、問いにも規則 3）。新しい規則・判断は足さない。
物差しは 482 節の道具（kotoyui_ask_loss_stage_run）をそのまま使う。
実測とは別に、採点だけを確かめる模擬を 2 つ置く（実測の数に足さない）:
  模擬 段2: X7 の問いで、正しく読めた行 4 を表にだけ入れない（表から行 4 を隠し、行の入り方を 保留 にする）。
  模擬 4b: X7 の問いで、最後の答えだけを 鉛筆 に入れ替える。
特徴（「何か小さい物」の 小さい）が読みに残るかと、物の名が不明として持てたかを、行ごとに別々に出す。
手の判定は、初めて抜けた段・抜けた段の並び・混入の行・答えに響かず を問いごとに先に埋め、道具の判定と照らす。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kotoyui_ask_loss_stage_run as T  # noqa: E402

VERSION = "崩れた形の新しい文を物差しで数える v0"

LEDGER = ["13日は、鍋に鉛筆を入れた。", "13日に、缶に何か小さい物を入れた。", "14日には、籠に何も入れなかった。",
          "14日に、皿を瓶に入れた。", "15日に、鞄の中へ帽子を入れた。", "15日に、鉢へ切手を入れた。"]
ROWS = [T._r("鉛筆", "鍋", 13, True), T._r(None, "缶", 13, True), T._r(None, "籠", 14, False, True),
        T._r("皿", "瓶", 14, True), T._r("帽子", "鞄の中", 15, True), T._r("切手", "鉢", 15, True)]
FEATURE = {2: "小さい"}
Q = T._q
ASKS = [
    (Q("X1 日を話題にした記録", "物", 13, "鍋", need={1: T.OBJ}, right=["鉛筆"]), "13日に鍋に何を入れましたか"),
    (Q("X2 有無・何か小さい物", "有無", 13, "缶", need={2: T.EX}, right="有り"), "13日に缶に何か入れましたか？"),
    (Q("X3 物・何か小さい物", "物", 13, "缶", need={2: T.OBJ}, right=("開く", [2]), src="物の名が無い"), "13日に缶に何を入れましたか"),
    (Q("X4 有無・全面の否定", "有無", 14, "籠", need={3: T.NEG}, right="無し"), "14日に籠に何か入れましたか？"),
    (Q("X5 言い換え", "物", 15, "鞄", need={5: T.OBJ}, right=["帽子"]), "15日に鞄に何を入れましたか"),
    (Q("X6 根が疑問の語", "物", 15, "鉢", need={6: T.OBJ}, right=["切手"]), "15日に鉢へ入れたものは何ですか"),
    (Q("X7 明示（対照）", "物", 14, "瓶", need={4: T.OBJ}, right=["皿"]), "14日に瓶に何を入れましたか"),
    (Q("X8 有無・合う行が無い", "有無", 16, "鍋", right="不明", src="合う行が無い"), "16日に鍋に何か入れましたか？"),
]
# 手の判定（道具を流す前に固定）: 初めて抜けた段、抜けた段の並び、混入の行、答えに響かず。
HAND = {
    "X1 日を話題にした記録": ("1", ["1", "4a", "4b"], [], False),
    "X2 有無・何か小さい物": ("なし", [], [], False),
    "X3 物・何か小さい物": ("1", ["1", "4b"], [], False),
    "X4 有無・全面の否定": ("1", ["1", "4b"], [], False),
    "X5 言い換え": ("4a", ["4a", "4b"], [], False),
    "X6 根が疑問の語": ("3", ["3", "4b"], [], False),
    "X7 明示（対照）": ("なし", [], [], False),
    "X8 有無・合う行が無い": ("なし", [], [], False),
    "模擬 段2": ("2", ["2", "4a", "4b"], [], False),
    "模擬 4b": ("4b", ["4b"], [], False),
}


class _Hide:
    """模擬だけ: 表から決めた ID を隠す。"""

    def __init__(self, L, ids):
        self.L, self.ids = L, set(ids)

    def table(self):
        return [x for x in self.L.table() if x["ID"] not in self.ids]


def features(rows):
    out = []
    for i, f in FEATURE.items():
        got = rows[i - 1]["読み"]["物"]
        out.append(dict(行=i, 特徴=f, 特徴が読みに残る=bool(got) and f in str(got), 物の名が不明として持てた=got in (None, ""), 読み=got))
    return out


def _short(v):
    return dict(初めて=v["初めて抜けた段"], 並び=[s.split(" ")[0] for s in v.get("抜けた段", [])],
                混入=[m["行"] for m in v.get("混入", [])], 響かず=bool(v.get("答えに響かず")))


def run(parse):
    L, rows = T.build(parse, LEDGER, True)
    res = dict(版=VERSION, 物差し=T.VERSION, 組="規則1〜3", 行=[[x["行"], x["表"]["結果"], x["読み"]["物"], x["読み"]["先"],
                                                        x["読み"]["日"], x["読み"]["実行"], x["読み"]["否定"]] for x in rows],
               特徴=features(rows), 問い={}, 模擬={})
    for ask, text in ASKS:
        res["問い"][ask[0]] = T.score_one(parse, L, rows, ROWS, ask, text, True)
    ask7, text7 = ASKS[6]
    rows2 = [dict(x, 表=dict(結果="保留", 足りない=[])) if x["行"] == 4 else x for x in rows]
    res["模擬"]["模擬 段2"] = T.score_one(parse, _Hide(L, ["S-4"]), rows2, ROWS, ask7, text7, True)
    res["模擬"]["模擬 4b"] = T.score_one(parse, L, rows, ROWS, ask7, text7, True, swap=["鉛筆"])
    n = list(res["問い"].values())
    sysn = [v for v in n if v["段0"] != "物の名が無い"]
    res["合計"] = dict(分母=len(n), 初めて抜けた段={s.split(" ")[0]: sum(1 for v in n if v["初めて抜けた段"] == s.split(" ")[0]) for s in T.STAGES},
                     なし=sum(1 for v in n if v["初めて抜けた段"] == "なし"), 答えに響かず=sum(1 for v in n if v.get("答えに響かず")),
                     混入=sum(1 for v in n if v["混入"]), 段0_物の名が無い=len(n) - len(sysn),
                     原文で足りるのに答えられない=sum(1 for v in sysn if not v.get("答えが正しい")), 原文で足りる分母=len(sysn),
                     要らない聞き返しの候補=sum(1 for v in n if v.get("要らない聞き返しの候補")))
    allv = dict(res["問い"], **res["模擬"])
    rows_c = []
    for name, (first, seq, mixed, quiet) in HAND.items():
        got = _short(allv[name])
        want = dict(初めて=first, 並び=seq, 混入=mixed, 響かず=quiet)
        rows_c.append(dict(名=name, **{k: got[k] == want[k] for k in want}, 手=want, 道具=got))
    res["照合"] = {k: sum(r[k] for r in rows_c) for k in ("初めて", "並び", "混入", "響かず")}
    res["照合"]["件数"] = len(rows_c)
    res["照合"]["違った"] = [r for r in rows_c if not all(r[k] for k in ("初めて", "並び", "混入", "響かず"))]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, T.VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    w(dict(行=res["行"], 特徴=res["特徴"]))
    for part in ("問い", "模擬"):
        for name, y in res[part].items():
            w(dict(名=name, **{k: y.get(k) for k in ("段0", "初めて抜けた段", "抜けた段", "混入", "答え", "届いた行", "答えに響かず", "詳しく", "注記")}))
    w(dict(合計=res["合計"]))
    w(dict(照合=res["照合"]))


if __name__ == "__main__":
    main()
