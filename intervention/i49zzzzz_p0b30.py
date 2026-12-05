"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #330）: 173 節の会話で、156 節の二段検索の決まりのまま、起点の本文で引き直すと根拠の行へ戻れるか（174 節、公開の 1 問診断）。

本体: 156 節の二段（`i49zzzzz_p0b12._one`）。第 1 回 = 問いで全行を平らに引いた首位、第 2 回 = その行の本文だけで残りの行を引いた首位。
参考（別欄、本体の成績に足さない）: 人が渡した行を起点に、その本文だけで残りの行を引く。
人が書き換えた検索語や正解の行は渡さない。上位の幅・重みは据え置き。行の名札は会話の位置。
文は研究担当の物で、リポジトリには入れない（位置と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12

SEARCHERS = B12.SEARCHERS


def from_row(col, rows, start, watch):
    """start の本文で、start を除いた行を引く。→ dict(首位, 首位の点, 同点の数, 見る行の順位（範囲）, 点)。"""
    text = dict(rows)[start]
    rest = [(i, x) for i, x in rows if i != start]
    sc = {k: float(v) for k, v in B4.scores(col, rest, text, None).items()}
    top = max(sc.values())
    tops = sorted((i for i, v in sc.items() if v == top), key=int)
    rank = {w: [1 + sum(v > sc[w] for v in sc.values()), sum(v >= sc[w] for v in sc.values())] for w in watch if w in sc}
    return dict(起点=start, 首位=tops, 首位の点=top, 首位の同点の数=len(tops), 見る行の順位=rank, 点=sc)


def measure(mat):
    rows = list(mat["行"].items())
    watch = mat["見る行"]
    out = {}
    for col in SEARCHERS:
        two = B12._one(col, rows, mat["問い"], [])
        first = two["第1回"]["首位"]
        out[col] = dict(第1回の首位=first,
                        本体_本文の起点=[from_row(col, rows, f, watch) for f in first],
                        参考_人が渡した起点=from_row(col, rows, mat["参考の起点"], watch))
    return dict(検索器=list(SEARCHERS), 見る行=watch, 結果=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
