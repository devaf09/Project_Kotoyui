"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #309・#311）: 対象に合う部分を人が渡した時、今の採点器で 3 つの答えの候補を区別できるか（169 節、診断）。

168 節の 3 版の行 08 について、渡す物を 3 通りにする: 08 全文、問いの対象についての部分、もう一方の物についての部分（対象を意図的に取り違えた対照）。
部分は人が原文から抜き出した資料（読点で前後に分け、読点は落とす）。09 から対象を探す処理は評価の外。
候補は 3 つで全部の版・入力に共通（人が与えた文）。採点器は既存の S（行ごとの鍵）と G（共通する連続 2 文字の数）、
向きは「候補を行、渡した物を問い」、点が大きいほど上。首位が 2 つ以上なら「同点で選べない」と記録し、候補の語や重みは結果を見て直さない。
文は研究担当の物で、リポジトリには入れない（版・入力・候補の名札と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4

SEARCHERS = B4.COLS[:2]
VERSIONS = ["A", "B", "C"]
INPUTS = ["08 全文", "対象の部分", "取り違えの部分"]
TIE = "同点で選べない"


def pick(sc):
    """→ (首位の名札 か TIE, 首位の集合)。"""
    top = max(sc.values())
    tops = sorted(k for k, v in sc.items() if v == top)
    return (tops[0] if len(tops) == 1 else TIE), tops


def ranks(sc):
    return {k: 1 + sum(w > v for w in sc.values()) for k, v in sc.items()}


def measure(mat):
    """mat = dict(候補={名札: 文}, 版={版: {入力: 文}}, 意味の正解={版: {入力: 名札}})。意味の正解は採点の後で並べるだけ。"""
    cands = list(mat["候補"].items())
    out = {}
    for v in VERSIONS:
        out[v] = {}
        for inp in INPUTS:
            cell = {}
            for col in SEARCHERS:
                sc = B4.scores(col, cands, mat["版"][v][inp], None)
                sc = {k: float(x) for k, x in sc.items()}
                p, tops = pick(sc)
                cell[col] = dict(点=sc, 順位=ranks(sc), 選んだ候補=p, 首位=tops)
            out[v][inp] = dict(検索器=cell, 対象に合う候補=mat["意味の正解"][v][inp])
    return dict(候補=[k for k, _ in cands], 検索器=list(SEARCHERS), 版=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
