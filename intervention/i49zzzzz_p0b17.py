"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #265）: 操作と効果の間に一言を挟むと、前後を読む取得が効果に届かなくなるか（161 節、位置の効果の検算）。

資料: 研究担当が用意した未見の 10 行の場面と、用途の問い 1 つ。版 A = そのままの順、版 B = 行 07 だけを 05 と 06 の間へ移した順。
行 ID は文の中身に付けたまま（版 B でも 06 は同じ文）。検索文には ID を含めず、検索器に正解の役割は渡さない。
比べる物（S・G それぞれ）: 平らな首位、首位の前後 1 行（同点なら各起点と和集合）、同じ返却行数での平らな上位（境目の同点の範囲つき）。
05 を指定した前後 1 行は別欄の診断で、検索の成績に足さない。位置の効果の検算で、用途を機械が答えたとは数えない。
文は外の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12
import i49zzzzz_p0b16 as B16

SEARCHERS = B12.SEARCHERS


def record(got, evidence):
    got = list(got)
    return dict(取得集合=got, 行ごと={p: p in got for p in evidence}, 根拠がそろう=set(evidence) <= set(got),
                余分な行=[i for i in got if i not in evidence], 返却数=len(got))


def measure(rows_by_id, order, question, evidence, upper_from):
    rows = [(i, rows_by_id[i]) for i in order]
    out = {}
    for col in SEARCHERS:
        sc = B4.scores(col, rows, question, None)
        starts = B12._tops(sc)
        each = {s: record(B16.window(order, s), evidence) for s in starts}
        union = [i for i in order if any(i in B16.window(order, s) for s in starts)]
        ctrl = B16.top_n(sc, len(union))
        out[col] = dict(起点=starts, 起点ごと=each, 和集合=record(union, evidence),
                        対照=dict(**ctrl, 確実に入る行での回収=record(ctrl["確実に入る行"], evidence)))
    return dict(順=list(order), 結果=out, 上限診断=dict(起点=upper_from, **record(B16.window(order, upper_from), evidence)))


def run(scene):
    return {v: measure(scene["行"], order, scene["問い"], scene["根拠"], "05") for v, order in scene["版"].items()}


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(dict(検索器=list(SEARCHERS), 版=run(s)), ensure_ascii=False, indent=1))
