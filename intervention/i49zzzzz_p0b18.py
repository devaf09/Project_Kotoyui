"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #268）: 意味を保った問いの言い換えで、効果の行の点と順位がどう変わるか（162 節、既知資料への事後診断）。

資料: 161 節の 10 行の場面（版 A の並び。平らな検索は行の順に依らないので片方だけ）。
問い = 元の問いと、場所を示す修飾だけを外した問いの 2 つ。S・G それぞれで、根拠の行（05・06）の点と順位の範囲、首位と同点、
決めた予算（S は 3 行、G は 5 行）で各行が「必ず残る／同点処理しだい／入らない」のどれかを書く。
汎化の成績には足さない。文は外の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12
import i49zzzzz_p0b13 as B13

SEARCHERS = B12.SEARCHERS


def keep(sc, i, budget):
    lo, hi = B13._range(sc, i)
    return "必ず残る" if hi <= budget else ("入らない" if lo > budget else "同点処理しだい")


def one(rows, question, watch, budget):
    out = {}
    for col in SEARCHERS:
        sc = B4.scores(col, rows, question, None)
        tops = B12._tops(sc)
        out[col] = dict(首位=tops, 単独首位=len(tops) == 1, 予算=budget[col],
                        行={i: dict(点=round(float(sc[i]), 4), 順位の範囲=B13._range(sc, i), 予算で=keep(sc, i, budget[col])) for i in watch})
    return out


def run(scene, questions, watch=("05", "06")):
    rows = [(i, scene["行"][i]) for i in scene["版"]["A"]]
    budget = {SEARCHERS[0]: 3, SEARCHERS[1]: 5}
    return {name: one(rows, q, list(watch), budget) for name, q in questions.items()}


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(dict(検索器=list(SEARCHERS), 結果=run(s, s["問いの対"])), ensure_ascii=False, indent=1))
