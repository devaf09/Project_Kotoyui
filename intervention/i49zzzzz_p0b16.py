"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #262）: 見つけた行の前後を読むだけで、用途の根拠が届くか（160 節、条件を見た後の追試・開発診断）。

資料: 159 節の 16 行、用途の問いだけ。起点 = 問いで平らに引いた首位の行（S と G それぞれ）。
取得集合 = 各起点と前後 1 行ずつ（端は打ち切り、重複は除く）。起点が同点なら各起点の集合と和集合の両方。
対照 = 同じ問いで平らに引いた上位の行を、取得集合と同じ数だけ。予算の境目が同点なら、その点の行の範囲と同点の件数。
上限診断（別欄、検索の成績に足さない）= 根拠の行を知って起点にした前後 1 行。
文は外の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。答えは作らない。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12

SEARCHERS = B12.SEARCHERS


def window(ids, at, k=1):
    i = ids.index(at)
    return ids[max(0, i - k): i + k + 1]


def top_n(sc, n):
    """上位 n 行。境目が同点なら、確実に入る行・境目の同点の行・同点の件数を返す。"""
    order = sorted(sc.values(), reverse=True)
    edge = order[n - 1]
    sure = sorted(i for i, v in sc.items() if v > edge)
    tie = sorted(i for i, v in sc.items() if v == edge)
    return dict(確実に入る行=sure, 境目の同点の行=tie, 境目の同点の件数=len(tie), 境目から入る数=n - len(sure))


def cover(got, groups, parts):
    got = set(got)
    return dict(組ごと={"・".join(g): set(g) <= got for g in groups}, 行ごと={p: p in got for p in parts}, 読んだ行の数=len(got))


def measure(rows_by_id, question, groups, parts, upper_from):
    ids = sorted(rows_by_id)
    rows = [(i, rows_by_id[i]) for i in ids]
    out = {}
    for col in SEARCHERS:
        sc = B4.scores(col, rows, question, None)
        starts = B12._tops(sc)
        each = {s: dict(取得集合=window(ids, s), **cover(window(ids, s), groups, parts)) for s in starts}
        union = sorted(set(x for s in starts for x in window(ids, s)))
        ctrl = top_n(sc, len(union))
        out[col] = dict(起点=starts, 起点ごと=each, 和集合=dict(取得集合=union, **cover(union, groups, parts)),
                        対照=dict(**ctrl, 確実に入る行での回収=cover(ctrl["確実に入る行"], groups, parts)))
    up = window(ids, upper_from)
    return dict(行の数=len(ids), 検索器=list(SEARCHERS), 結果=out, 上限診断=dict(起点=upper_from, 取得集合=up, **cover(up, groups, parts)))


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    q = s["問い"]["用途"]
    groups = [q["根拠"]] + q["根拠の別の組"]
    print(json.dumps(measure(s["行"], q["文"], groups, ["05", "06", "07"], "05"), ensure_ascii=False, indent=1))
