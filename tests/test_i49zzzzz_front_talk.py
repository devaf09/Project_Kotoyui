"""問いの入口 v0.6（状態の持ち越し）の確かめ（手で書いた語の並び、架空）。"""
import copy
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_situation_front as F  # noqa: E402
import test_i49zzzzz_front_v05 as V  # noqa: E402

parse, Q = V.parse, V.Q
SAME = ("回答", "回答の出所", "根拠", "保留の理由", "思考の波", "返事の宛先", "肯否の照合", "物の場所", "担い手", "状況波")
CASES = (("甲「丙は表に」", "乙「丙は裏に」"), ("甲「丙は表に」", "乙「丙は裏に」", "丁「見た」", "丁「丙は表に」"),
         ("甲「丙は表に」", "乙「丙は裏に」", "丁「甲の話を読む」", "丁「丙は表に」"), ("丙は表に", "丙は裏に"), ("甲「丙は表に」",), ("丁「見た」",))


def _talk(*lines):
    t = F.open_talk()
    for s in lines:
        t = F.hear(t, s, parse)
    return t


def test_without_waiting_the_carried_state_answers_exactly_like_rebuilding_from_the_text():
    for lines in CASES:
        a5, a6 = F.answer5(dict(id="x", lines=list(lines), question=Q), parse), F.ask(_talk(*lines), Q, parse)
        assert {k: a6[k] for k in SAME} == {k: a5[k] for k in SAME}, lines
        assert a6["待った刻み"] == 0 and a6["刻み"] >= len(lines)


def test_lines_are_received_once_and_asking_or_hearing_does_not_change_the_earlier_state():
    t = _talk("甲「丙は表に」", "乙「丙は裏に」")
    snap = copy.deepcopy(t["波"]["記録"]), t["波"]["器"].S.copy(), list(t["行"])
    first = F.ask(t, Q, parse)
    t2 = F.hear(F.hear(t, "丁「見た」", parse), "丁「丙は表に」", parse)
    assert F.ask(t, Q, parse) == first and t["波"]["記録"] == snap[0] and (t["波"]["器"].S == snap[1]).all() and t["行"] == snap[2]
    assert [r["ID"] for r in t2["波"]["記録"]] == ["1", "2", "3", "4"] and F.ask(t2, Q, parse)["回答"] == "表の台"


def test_waiting_fades_a_preference_back_to_a_hold_but_keeps_the_candidates():
    t = _talk("甲「丙は表に」", "乙「丙は裏に」", "丁「見た」", "丁「丙は表に」")
    near, far = F.ask(F.wait(t, 16), Q, parse), F.ask(F.wait(t, 4096), Q, parse)
    assert near["回答"] == "表の台" and far["回答"] == F.S.HOLD and far["保留の理由"] == F.SPLIT_WHY and far["待った刻み"] == 4096
    assert [c["場所"] for c in far["思考の波"]["候補"]] == ["表の台", "裏の台"] and far["思考の波"]["候補"][0]["支持"] < 0.2
    assert far["刻み"] == near["刻み"] + 4080


def test_a_hold_lists_the_split_candidates_with_their_sources():
    a = F.ask(_talk("甲「丙は表に」", "乙「丙は裏に」", "丁「甲の話を読む」", "丁「丙は表に」"), Q, parse)
    assert a["回答"] == F.S.HOLD and a["保留の内訳"] == [dict(場所="表の台", 出どころ=["甲"], 出どころ不明の報告=0, 場所の行=["1", "4"]),
                                                  dict(場所="裏の台", 出どころ=["乙"], 出どころ不明の報告=0, 場所の行=["2"])]
    assert "保留の内訳" not in F.ask(_talk("甲「丙は表に」"), Q, parse)
