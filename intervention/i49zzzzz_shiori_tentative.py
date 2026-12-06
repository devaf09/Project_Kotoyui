"""栞・仮番号の対照 v0.1（掲示板 #475・#486、使い捨ての試験状態）。

試験側が、一つの出来事として切り出した行（出典と文）を渡す。ことゆいが二人を自力で分離したかは測らない（未測定）。
条件は、番号なし（行の鍵は出典）と、仮番号あり（行の鍵は試験側が渡す固定の番号。入れ替えも試す）。
後報は、同じ初期状態から一つずつ独立に受ける。照合口は既存の `attach2` の「固有の手掛かりだけ」（135・191 節）で、
記録には問いが無いので (文, 文) で渡す（191 節と同じ形）。番号は照合の証拠に使わず、出力は元の出典へ戻す。
後報を人物と結ぶ入口は無いので、人物の欄は作らず「未接続」と書く。状態を書き換えず、人物も作らない。
本体・既存の仮の板・属性の表の形式は変えない。乱数なし。
"""
from __future__ import annotations

import copy

import i49zzzzz_attach as A

VERSION = "栞・仮番号の対照 v0.1"
CUE = A.METHODS2[2]
HOLD = "未確認"
NOT_WIRED = "未接続（後報を人物と結ぶ入口なし）"


def new_state(events, numbers=None):
    """events = [{出典, 文}]。numbers = {出典: 仮番号} か None。"""
    rows = []
    for e in events:
        r = dict(出典=e["出典"], 文=e["文"])
        if numbers is not None:
            r["仮番号"] = numbers[e["出典"]]
        rows.append(r)
    return dict(出来事=rows, 人物=[], 記録=[])


def _key(r):
    return r.get("仮番号", r["出典"])


def receive(state, utt, given=None):
    """後報 1 つを受ける。→ (新しい状態, 記録)。元の状態は変えない。given = 試験側が渡す正しい出典（参考の欄、照合には使わない）。"""
    st = copy.deepcopy(state)
    back = {_key(r): r["出典"] for r in st["出来事"]}
    if utt is None:
        rec = dict(発話=None, 照合口=dict(出典=None, 根拠={}), 参考=given, 人物=NOT_WIRED)
    else:
        got, why = A.attach2(dict(記録={_key(r): (r["文"], r["文"]) for r in st["出来事"]}, 照会=utt), CUE)
        rec = dict(発話=utt, 照合口=dict(出典=HOLD if got is None else back[got], 根拠={back[k]: v for k, v in why.items()}),
                   参考=given, 人物=NOT_WIRED)
    st["記録"].append(rec)
    return st, rec


def check(before, after):
    """出典・番号の保持と、人物を作っていないことを確かめる。"""
    keep = [(r["出典"], r.get("仮番号")) for r in before["出来事"]] == [(r["出典"], r.get("仮番号")) for r in after["出来事"]]
    return dict(出典と番号の保持=keep, 人物の数=len(after["人物"]), 出来事の数=len(after["出来事"]))


def run(events, conds, utts, empty_utts=()):
    """conds = {条件名: numbers か None}。utts = [{ID, 文 か None, 参考}]。empty_utts は空の状態で受ける。"""
    out = []
    for name, numbers in conds.items():
        s0 = new_state(events, numbers)
        for u in utts:
            s1, rec = receive(s0, u["文"], u.get("参考"))
            out.append(dict(条件=name, ID=u["ID"], **rec, **check(s0, s1)))
    e0 = new_state([], None)
    for u in empty_utts:
        s1, rec = receive(e0, u["文"], u.get("参考"))
        out.append(dict(条件="空の状態", ID=u["ID"], **rec, **check(e0, s1)))
    return out


def invariance(rows, conds):
    """条件の違い（番号の有無・入れ替え）で、照合口の出典が変わったか。→ {ID: bool（全条件で同じ）}。"""
    by = {}
    for r in rows:
        if r["条件"] in conds:
            by.setdefault(r["ID"], set()).add(r["照合口"]["出典"])
    return {k: len(v) == 1 for k, v in by.items()}


def wrong(rows):
    """不当な結合: 参考の出典があり、照合口がそれと違う出典を出した数（未確認は数えない）。"""
    return sum(1 for r in rows if r["参考"] and r["照合口"]["出典"] not in (HOLD, None, r["参考"]))
