"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #322）: 別の書き手・別の題材の短い会話で、元の問いの上位 2 行と上位 4 行を同じ順位表から読む（172 節、公開の 1 問診断）。

行 = 会話の発話（話し手の名と発言。位置の番号は検索の入力から除く）。検索器は既存の S（行ごとの鍵）と G（共通する連続 2 文字の数）。
上位 k 行 = k 位の点以上の行を全部（境界の同点を含める）。境界で同点の行の数と、含めた行の数を記録する。
人名・言い換えは足さない。答えの生成と、未知の会話全体の正答率は測らない。
文は研究担当の物で、リポジトリには入れない（行の位置と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4

SEARCHERS = B4.COLS[:2]
KS = (2, 4)


def top_k(sc, k):
    """→ dict(返した行, 返した行の数, 境界の点, 境界で同点の行の数)。返した行は点の大きい順（同点は位置の順）。"""
    order = sorted(sc, key=lambda i: (-sc[i], i))
    edge = sc[order[min(k, len(order)) - 1]]
    got = [i for i in order if sc[i] >= edge]
    return dict(返した行=got, 返した行の数=len(got), 境界の点=edge, 境界で同点の行の数=sum(sc[i] == edge for i in sc))


def measure(mat):
    rows = list(mat["行"].items())
    out = {}
    for col in SEARCHERS:
        sc = {k: float(v) for k, v in B4.scores(col, rows, mat["問い"], None).items()}
        order = sorted(sc, key=lambda i: (-sc[i], i))
        out[col] = dict(点=sc, 順位表=order, **{f"上位{k}行": top_k(sc, k) for k in KS})
    return dict(行の数=len(rows), 検索器=list(SEARCHERS), 結果=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
