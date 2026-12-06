"""栞・番号の結び v0.1（掲示板 #489〜#491、使い捨ての試験状態）。

B0（基準）: 出典ごとに文の鍵 text_key(文) を持ち、後報の鍵との近さで出典を比べ、付番表を引く。
W（波）: 記憶 M = Σ 出典ごとに text_key(文) × 番号の波（102 節の「結んで足す」）。後報の鍵の位相を引き、登録した候補番号の波との近さで番号を比べる。
         番号を外から指定せず、登録済みの候補から読み出す。未知の番号は生成しない。付番表は出典へ戻す時だけ使う。
R2（参考条件）: 試験側が正しい番号の波を渡し、M から番号の位相を引いて、試験側が渡した状況の候補（出典の文の鍵）と比べる。
各方式の生の近さ・順位・同点・出典順にそろえた符号つき点差（出典の 1 番目 − 2 番目）を返す。保留の幅は置かない。方式の間で点を直接比べない。
既存の部品は `i49zzzs_bind_state` の text_key と waves だけ。人物への結合・本体の更新はしない。乱数なし。
"""
from __future__ import annotations

import numpy as np

import i49zzzs_bind_state as SB

VERSION = "栞・番号の結び v0.2"  # v0.2（#494）: 丸める前の近さと点差も残す。順位・同点は v0.1 と同じく 6 桁に丸めた値で決める
DIMS = 1024


def _near(a, b):
    return float(np.real(np.vdot(a, b)) / len(a))


def num_waves(numbers, dims=DIMS):
    """番号の値 → 記号の波（waves の番号の値の行）。"""
    w = SB.waves(max(numbers) + 1, dims)
    return {n: w[n] for n in numbers}


def _rank(scores):
    """scores = [(名, 点)] → [dict(名, 近さ, 順位, 同点の数)]。順位は大きい順、同点は同じ順位。"""
    vals = [round(v, 6) for _, v in scores]
    return [dict(名=k, 近さ=round(v, 6), 生の近さ=float(v), 順位=1 + sum(x > round(v, 6) for x in vals), 同点の数=vals.count(round(v, 6))) for k, v in scores]


def b0(events, table, utt, dims=DIMS):
    q = SB.text_key(utt, dims)
    sc = [(e["出典"], _near(SB.text_key(e["文"], dims), q)) for e in events]
    rows = _rank(sc)
    top = [r["名"] for r in rows if r["順位"] == 1]
    return dict(方式="B0", 点=rows, 点差=round(sc[0][1] - sc[1][1], 6), 生の点差=float(sc[0][1] - sc[1][1]), 一位=top, 一位の番号=[table[s] for s in top])


def memory(events, table, dims=DIMS):
    nw = num_waves(sorted(table.values()), dims)
    m = np.zeros(dims, dtype=np.complex64)
    for e in events:
        m += SB.text_key(e["文"], dims) * nw[table[e["出典"]]]
    return m, nw


def w(events, table, utt, dims=DIMS):
    m, nw = memory(events, table, dims)
    r = m * np.conj(SB.text_key(utt, dims))
    order = [table[e["出典"]] for e in events]          # 出典順にそろえる
    sc = [(n, _near(nw[n], r)) for n in order]
    rows = _rank(sc)
    top = [r["名"] for r in rows if r["順位"] == 1]
    back = {v: k for k, v in table.items()}
    return dict(方式="W", 点=rows, 点差=round(sc[0][1] - sc[1][1], 6), 生の点差=float(sc[0][1] - sc[1][1]), 一位=top, 一位の出典=[back[n] for n in top])


def r2(events, table, number, dims=DIMS):
    """参考条件: 試験側が正しい番号と状況の候補を渡す。"""
    m, nw = memory(events, table, dims)
    r = m * np.conj(nw[number])
    sc = [(e["出典"], _near(SB.text_key(e["文"], dims), r)) for e in events]
    rows = _rank(sc)
    return dict(方式="R2（参考）", 渡した番号=number, 点=rows, 点差=round(sc[0][1] - sc[1][1], 6), 生の点差=float(sc[0][1] - sc[1][1]), 一位=[x["名"] for x in rows if x["順位"] == 1])


def run(groups, tables, utts, dims=DIMS):
    """groups = {組: [{出典, 文}] (2 件)}、tables = {付番: {出典: 番号}}、utts = [{ID, 文}]。"""
    out = []
    for g, events in groups.items():
        for tn, table in tables.items():
            for u in utts:
                out.append(dict(組=g, 付番=tn, ID=u["ID"], B0=b0(events, table, u["文"], dims), W=w(events, table, u["文"], dims)))
            for e in events:
                out.append(dict(組=g, 付番=tn, ID=f"R2:{e['出典']}", R2=r2(events, table, table[e["出典"]], dims)))
    return out
