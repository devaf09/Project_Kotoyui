"""問いの入口 v0.7（聞き返しと訂正の取り下げ）の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_situation_front as F  # noqa: E402
import test_i49zzzzz_front_v05 as V  # noqa: E402

X, S, Q = V.X, V.S, V.Q


def _read(who, whom):
    """who「whom の話を読む」の語の並び。"""
    return [(1, who, "NOUN", 6, "dep", who), (2, whom, "NOUN", 4, "nmod", whom), (3, "の", "ADP", 2, "case", "の"),
            (4, "話", "NOUN", 6, "obj", "話"), (5, "を", "ADP", 4, "case", "を"), (6, "読む", "VERB", 0, "ROOT", "読む"), (7, "。", "PUNCT", 6, "punct", "。")]


S["己「丙は表に」"], S["己「丙は裏に」"] = X._put("己", "丙", "表", "台"), X._put("己", "丙", "裏", "台")
S["己「丁の話を読む」"], S["己「乙の話を読む」"], S["丁「乙の話を読む」"] = _read("己", "丁"), _read("己", "乙"), _read("丁", "乙")
BACK = "乙「" + F.ASK_BACK + "」"
S[BACK] = [(1, "乙", "NOUN", 3, "dep", "乙"), (2, "誰", "PRON", 3, "nsubj", "誰"), (3, "確かめる", "VERB", 0, "ROOT", "確かめ"), (4, "？", "PUNCT", 3, "punct", "？")]
parse = V.parse
QUOTE = ("甲「丙は表に」", "乙「丙は裏に」", "丁「甲の話を読む」", "丁「丙は表に」")
SEEN = ("甲「丙は表に」", "乙「丙は裏に」", "丁「見た」", "丁「丙は表に」")


def _talk(*lines, version=F.VERSION7):
    t = F.open_talk(version=version)
    for s in lines:
        t = F.hear(t, s, parse)
    return t


def _asked(*lines):
    t = _talk(*lines)
    first = F.ask(t, Q, parse)
    t, q = F.ask_back(t, first)
    return t, first, q


def test_a_hold_asks_back_once_and_an_own_observation_in_the_reply_becomes_a_vote():
    t, first, q = _asked(*QUOTE)
    assert first["回答"] == F.S.HOLD and q == dict(番号=1, 文=F.ASK_BACK, 物=["丙"])
    a = F.ask(F.hear(t, "丁「見た」", parse), Q, parse)
    assert a["回答"] == "表の台" and a["根拠"] == [dict(行=1, 出どころ="甲", 説明の行=None), dict(行=4, 出どころ="丁", 説明の行="5")]
    note = a["聞き返しの記録"]["後からの説明"][0]
    assert note["した事"] == "付け直した" and note["報告の行"] == "4" and note["前の出どころ"] == ["甲"]
    again = F.ask(t, Q, parse)                                       # 返事が来なければ保留のまま。もう一度は聞かない
    assert again["回答"] == F.S.HOLD and F.ask_back(t, again)[1] is None
    t2, q2 = F.ask_back(F.hear(t, "丁「見ない」", parse), again)
    assert q2 is None and F.ask(t2, Q, parse)["回答"] == F.S.HOLD


def test_unreadable_reply_and_echoed_question_leave_the_hold():
    t, _, _ = _asked(*QUOTE)
    no = F.ask(F.hear(t, "丁「見ない」", parse), Q, parse)
    assert no["回答"] == F.S.HOLD and no["聞き返しの記録"]["後からの説明"][0]["した事"] == "出どころ不明のまま"
    echo = F.hear(t, BACK, parse)
    a = F.ask(echo, Q, parse)
    assert a["回答"] == F.S.HOLD and a["聞き返しの記録"]["記録"] == [dict(ID="5", 質問=1, 扱い="質問の再掲（使わない）")]
    late = F.ask(F.hear(echo, "丁「見た」", parse), Q, parse)          # 返事として受けるのは次の 1 行だけ
    assert late["回答"] == F.S.HOLD and late["聞き返しの記録"]["後からの説明"] == []


def test_no_question_when_not_on_hold_or_in_v06():
    t = _talk(*SEEN)
    assert F.ask(t, Q, parse)["回答"] == "表の台" and F.ask_back(t, F.ask(t, Q, parse))[1] is None
    t6 = _talk(*QUOTE, version=F.VERSION6)
    assert F.ask_back(t6, F.ask(t6, Q, parse)) == (t6, None) and "聞き返しの記録" not in F.ask(t6, Q, parse)


def test_reply_can_also_remove_a_vote_that_turns_out_to_be_hearsay():
    t, first, q = _asked("甲「丙は表に」", "乙「丙は裏に」", "丁「丙は表に」", "己「丙は裏に」")
    assert first["回答"] == F.S.HOLD and q is not None
    a = F.ask(F.hear(t, "己「乙の話を読む」", parse), Q, parse)
    assert a["回答"] == "表の台" and [c["出典"][0]["行"][-1].get("取り下げ") for c in a["思考の波"]["候補"]] == [None, "5"]


def test_own_denial_withdraws_the_vote_and_a_quotation_of_it_does_not_bring_it_back():
    denied = _talk(*SEEN, "丁「丙は表にない」")
    a = F.ask(denied, Q, parse)
    assert a["回答"] == F.S.HOLD and denied["波"]["記録"][-1]["刻み"][0]["した事"] == "取り下げた（本人の否定）"
    assert F.ask(_talk(*SEEN, "丁「丙は表にない」", version=F.VERSION6), Q, parse)["回答"] == "表の台"      # v0.6 は否定を票にしないだけで、前の票が残る
    quoted = _talk(*SEEN, "丁「丙は表にない」", "己「丁の話を読む」", "己「丙は表に」")
    assert F.ask(quoted, Q, parse)["回答"] == F.S.HOLD
    assert quoted["波"]["記録"][-1]["刻み"][0]["した事"] == "数えない（取り下げ済みの報告の引用）"
    assert F.ask(F.hear(denied, "丁「丙は表に」", parse), Q, parse)["回答"] == "表の台"                   # 本人が改めて言えば数え直す


def test_hearsay_does_not_overwrite_the_named_persons_own_vote():
    lines = ("甲「丙は表に」", "乙「丙は裏に」", "丁「乙の話を読む」", "丁「丙は表に」")
    a7 = F.ask(_talk(*lines), Q, parse)
    assert a7["回答"] == F.S.HOLD and a7["聞き返しの記録"]["食い違う伝聞"] == [dict(ID="4", 話者="丁", 出どころ="乙", 組=["丙", "表の台"], 本人の場所=["裏の台"])]
    assert F.ask(_talk(*lines, version=F.VERSION6), Q, parse)["回答"] == "表の台"                       # v0.6 は伝聞で本人の票を上書きしていた（欠点）


def test_v07_answers_like_v06_when_nothing_special_happens():
    for lines in (QUOTE, SEEN, ("丙は表に", "丙は裏に"), ("甲「丙は表に」",)):
        a6, a7 = F.ask(_talk(*lines, version=F.VERSION6), Q, parse), F.ask(_talk(*lines), Q, parse)
        assert {k: a7[k] for k in ("回答", "回答の出所", "根拠", "保留の理由", "思考の波")} == {k: a6[k] for k in ("回答", "回答の出所", "根拠", "保留の理由", "思考の波")}


# ---- v0.8（試し）: 返事かどうかを、旧欄（状況波あり）の宛先で決める ----
S["丁「確かめました」"] = [(1, "丁", "NOUN", 2, "dep", "丁"), (2, "確かめる", "VERB", 0, "ROOT", "確かめ"), (3, "た", "AUX", 2, "aux", "た")]


def _asked8(*after):
    t = _talk(*QUOTE, version=F.VERSION8)
    first = F.ask(t, Q, parse)
    t, q = F.ask_back(t, first)
    assert q == dict(番号=1, 文=F.ASK_BACK, 物=["丙"]) and t["聞き返し"]["位置"] == 4      # 質問の出力は v0.7 と同じ。位置は状態だけが持つ
    for s in after:
        t = F.hear(t, s, parse)
    return t, F.ask(t, Q, parse)


def _did(a):
    return [(r["ID"], r["扱い"][:8]) for r in a["聞き返しの記録"]["記録"]]


def test_v08_takes_a_reply_addressed_to_the_question_even_after_another_line():
    t, a = _asked8("丁「確かめました」")
    assert a["回答"] == "表の台" and _did(a) == [("5", "返事として受けた")] and t["聞き返し"]["待ち"] is None
    t, a = _asked8("乙「丙は裏に」", "丁「確かめました」")
    assert a["回答"] == "表の台" and _did(a) == [("5", "宛先が質問でない"), ("6", "返事として受けた")] and t["聞き返し"]["待ち"] is None
    near = a["聞き返しの記録"]["記録"][1]["宛先の近さ"]
    assert max(near, key=near.get) == "0"                           # 0 = 質問の行
    old = _talk(*QUOTE)                                             # v0.7 は次の 1 行だけを返事として読むので、同じ並びで保留のまま
    old, _ = F.ask_back(old, F.ask(old, Q, parse))
    for s in ("乙「丙は裏に」", "丁「確かめました」"):
        old = F.hear(old, s, parse)
    assert F.ask(old, Q, parse)["回答"] == F.S.HOLD


def test_v08_keeps_waiting_on_lines_not_addressed_to_the_question():
    t, a = _asked8("乙「丙は裏に」")
    assert a["回答"] == F.S.HOLD and t["聞き返し"]["待ち"] is not None and F.ask_back(t, a)[1] is None
    t, a = _asked8("丁「見た」")                                     # 質問と語の重ならない返事は、宛先が質問にならず、返事として受けない（今の限界）
    assert a["回答"] == F.S.HOLD and _did(a) == [("5", "宛先が質問でない")]
    t, a = _asked8(BACK, "丁「確かめました」")                        # 再掲の後の返事は、再掲の行の方が近く、返事として受けない（今の限界）
    assert a["回答"] == F.S.HOLD and _did(a) == [("5", "質問の再掲（使わ"), ("6", "宛先が質問でない")]
