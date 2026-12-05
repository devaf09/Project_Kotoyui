"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #402）: 同じ後報について、用件の候補集合と過去の記録の候補集合へ、既存の付け方（135 節の `attach2` の 3 方式）を別々に呼び、
発話番号ごとに横に並べる（191 節、架空資料での観測経路の確認）。

これは実験側が二つの呼出しを並べた観測であり、ことゆいが自力で統合した物ではない。記憶は書き換えない。新しい選択規則は無い。
入力は後報の本文と候補の文だけ。採点の読みは入力に入れない（呼ぶ側が別に持つ）。後報は各々独立に読み、順番は使わない。
用件の候補 = (問い, 日誌)。記録の候補 = (記録の文, 記録の文)（記録には問いが無いので、同じ文を二つの欄に入れる。手で置いた形）。
乱数なし。リポジトリに出すのは名札と数だけ。
"""
from __future__ import annotations

import i49zzzzz_attach as A

SETS = ("用件", "記録")
HOLD = "未確認"


def candidates(inp):
    """→ {用件: {名: (問い, 日誌)}, 記録: {名: (文, 文)}}。"""
    return {SETS[0]: {t["名"]: (t["問い"], t["日誌"]) for t in inp["用件"]},
            SETS[1]: {r["名"]: (r["文"], r["文"]) for r in inp["記録"]}}


def _plain(why):
    return {k: (sorted(v) if isinstance(v, (set, list)) else v) for k, v in why.items()}


def observe(inp):
    """→ [dict(番号, 話者, 用件={方式: dict(選んだ, 根拠)}, 記録={同})]。各後報は同じ候補に独立に当てる。"""
    cands = candidates(inp)
    out = []
    for u in inp["後報"]:
        row = dict(番号=u["番号"], 話者=u["話者"])
        for s in SETS:
            row[s] = {}
            for m in A.METHODS2:
                got, why = A.attach2(dict(記録=cands[s], 照会=u["文"]), m)
                row[s][m] = dict(選んだ=HOLD if got is None else got, 根拠=_plain(why))
        out.append(row)
    return out


def label(rows, inp):
    """名前を名札に替え、根拠を数だけにした形（リポジトリ用）。用件 = 用件1・2、記録 = 記録の名（R1 など）。"""
    tag = {t["名"]: f"用件{i + 1}" for i, t in enumerate(inp["用件"])}
    tag.update({r["名"]: r["名"] for r in inp["記録"]})
    tag[HOLD] = HOLD
    out = []
    for r in rows:
        y = dict(番号=r["番号"])
        for s in SETS:
            y[s] = {m: dict(選んだ=tag[v["選んだ"]], 根拠={tag[k]: (len(x) if isinstance(x, list) else x) for k, x in v["根拠"].items()})
                    for m, v in r[s].items()}
        out.append(y)
    return out
