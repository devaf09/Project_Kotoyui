"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #281）: 過去の例が無ければ分からない合成課題で、事例の選択と、選んだ記録からの結果の受け渡しを分けて見る（165 節）。

資料: 過去の事例 2 つ（結果の印は除いた本文）、未知の事例 2 つ（A・B）、共通の問い。結果表は世界 1・世界 2 の 2 つで、印だけが入れ替わる。
列: (1) 検索 = 既存 S・G で、未知の本文と問いから過去の事例を順位づけ（全点、首位の同点、A と B で首位が切り替わるか）。
(2) 受け渡し = 首位が一つに決まる時だけ、その事例の印を結果表から引く（同点なら保留）。
(3) 受け渡しの検算 = 正しい過去の事例を外から渡して印を引く。(4) 対照 = 過去の結果を伏せると印は決まらない（保留）。
結果表の読み出しは評価用の接続で、本体ではない。世界は独立な測定数にしない。乱数なし。文は外の物で、リポジトリには入れない（ID と印だけ）。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b20 as B20

SEARCHERS = B20.SEARCHERS
HOLD = "保留"


def hand_over(case_id, table):
    return HOLD if case_id is None or table is None else table[case_id]


def run(scene):
    ret = {u: B20.rank_cases(scene["過去の事例"], text + scene["問い"]) for u, text in scene["未知の事例"].items()}
    us = list(scene["未知の事例"])
    out = dict(検索=ret, 切り替わり={col: ret[us[0]][col]["首位"] != ret[us[1]][col]["首位"] for col in SEARCHERS}, 世界={})
    for w, table in scene["結果表"].items():
        rows = {}
        for u in us:
            right = scene["正しい過去の事例"][u]
            picked = {col: (ret[u][col]["首位"][0] if len(ret[u][col]["首位"]) == 1 else None) for col in SEARCHERS}
            rows[u] = dict(
                正しい印=table[right],
                受け渡し={col: dict(根拠にした事例=picked[col] or HOLD, 印=hand_over(picked[col], table),
                                  印が合う=hand_over(picked[col], table) == table[right], 根拠が合う=picked[col] == right) for col in SEARCHERS},
                受け渡しの検算=dict(根拠にした事例=right, 印=hand_over(right, table)),
                対照_結果を伏せる=hand_over(right, None))
        out["世界"][w] = rows
    return out


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(dict(検索器=list(SEARCHERS), **run(s)), ensure_ascii=False, indent=1))
