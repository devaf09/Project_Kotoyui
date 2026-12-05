"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #367）: 178 節の保存済み出力だけで、「二通りの波が一致したらその用件に進み、割れたら一度尋ねる」を机上で再集計する（181 節、既読資料の開発用の目安）。

本体・135 節の部品は変えない。新しいしきい値・日誌の書き換えは無い。実際に質問を出した件数ではない（机上の数）。
入力:
  意味に差の有る版: 178 節の `i49zzzzz_p0b34.measure` の 行ごと（欄・各波の採点）。候補は 2 つなので、当たり = 正解の作業、誤対象 = もう一方。
  両方に通る版: 179 節の `i49zzzzz_p0b35.measure` の 行ごと の 波の答え（名札）。正解は特定不能なので、一致すれば断定、割れれば確認。
分け: 差の有る版 = 直接正答 / 直接誤対象 / 確認。両方に通る版 = 確認 / 断定。
"""
from __future__ import annotations

WAVES = ("波・日誌ごと", "波・重ねた記憶")
CLEAR = ("直接正答", "直接誤対象", "確認")
BOTH = ("確認", "断定")


def decide_clear(x):
    a, b = (x[w]["採点"] for w in WAVES)
    if a != b:
        return CLEAR[2]
    return CLEAR[0] if a == "当たり" else CLEAR[1]


def decide_both(x):
    a, b = (x["波の答え"][w] for w in WAVES)
    return BOTH[0] if a != b else BOTH[1]


def recount_clear(per):
    rows = [x for x in per if x["欄"] == "意味に差の有る版"]
    out = [dict(ID=x["ID"], 判断=decide_clear(x), 従来=x["従来"], 波の採点=[x[w]["採点"] for w in WAVES]) for x in rows]
    return dict(会話=len(out), 集計={k: sum(y["判断"] == k for y in out) for k in CLEAR}, 行ごと=out)


def recount_both(per):
    out = [dict(ID=x["ID"], 判断=decide_both(x), 波の答え=[x["波の答え"][w] for w in WAVES]) for x in per]
    return dict(会話=len(out), 集計={k: sum(y["判断"] == k for y in out) for k in BOTH}, 行ごと=out)
