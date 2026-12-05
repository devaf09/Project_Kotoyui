"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #327）: 近傍取得の 2 条件を固定し、直前の発話が別件に成る別の会話に 1 回だけ当てる（173 節、公開の 1 問診断）。

行 = 会話の発話（話し手の名と発言、位置の番号は除く）。検索器は既存の S と G（172 節と同じ点数づけ）。
  ① 首位の前後 1 行（160 節の条件。首位が同点なら各首位の窓の和集合。端は打ち切り、重複は 1 回）。
  ② 上位 2 行（境界の同点を全部含める）と、それぞれの直前の発話 1 つ（先頭なら無し、重複は 1 回）。
  ③ 平らな順位表。
比べる物: ①・② と同じ行数の平らな上位の集合（境界の同点を全部含める。同点で同じ数に成らなければ、その事を記録する）。
発話の順は元の位置のまま。この例の点を見て条件を足さない。答えの生成と正答率は測らない。
文は研究担当の物で、リポジトリには入れない（位置と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b28 as B28

SEARCHERS = B4.COLS[:2]


def by_pos(ids):
    return sorted(set(ids), key=int)


def near_top(sc, order_ids):
    top = max(sc.values())
    starts = [i for i in order_ids if sc[i] == top]
    got = set()
    for s in starts:
        k = order_ids.index(s)
        got |= set(order_ids[max(0, k - 1): k + 2])
    return dict(起点=starts, 返した行=by_pos(got), 足した行=by_pos(got - set(starts)))


def top2_prev(sc, order_ids):
    t2 = B28.top_k(sc, 2)["返した行"]
    got = set(t2)
    for s in t2:
        k = order_ids.index(s)
        if k > 0:
            got.add(order_ids[k - 1])
    return dict(起点=by_pos(t2), 返した行=by_pos(got), 足した行=by_pos(got - set(t2)))


def flat_same(sc, n):
    t = B28.top_k(sc, n)
    return dict(t, 同じ行数に成った=t["返した行の数"] == n)


def measure(mat):
    rows = list(mat["行"].items())
    ids = [i for i, _ in rows]
    out = {}
    for col in SEARCHERS:
        sc = {k: float(v) for k, v in B4.scores(col, rows, mat["問い"], None).items()}
        a, b = near_top(sc, ids), top2_prev(sc, ids)
        a["返した行の数"], b["返した行の数"] = len(a["返した行"]), len(b["返した行"])
        out[col] = dict(点=sc, 順位表=sorted(sc, key=lambda i: (-sc[i], int(i))),
                        首位の前後1=dict(a, 同じ行数の平ら=flat_same(sc, a["返した行の数"])),
                        上位2行とそれぞれの直前=dict(b, 同じ行数の平ら=flat_same(sc, b["返した行の数"])))
    return dict(行の数=len(rows), 検索器=list(SEARCHERS), 結果=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
