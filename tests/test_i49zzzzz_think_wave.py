"""思考の波の経路 v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_think_wave as T  # noqa: E402


def _put(who, item, place_mod, place):
    """who「item は place_mod の place に ある」の語の並び。"""
    return [(1, who, "NOUN", 8, "nsubj", who), (2, item, "NOUN", 8, "nsubj", item), (3, "は", "ADP", 2, "case", "は"),
            (4, place_mod, "NOUN", 6, "nmod", place_mod), (5, "の", "ADP", 4, "case", "の"), (6, place, "NOUN", 8, "obl", place),
            (7, "に", "ADP", 6, "case", "に"), (8, "ある", "VERB", 0, "ROOT", "ある"), (9, "。", "PUNCT", 8, "punct", "。")]


S = {"甲「丙は東に」": _put("甲", "丙", "東", "台"), "乙「丙は西に」": _put("乙", "丙", "西", "台"), "丁「丙は東に」": _put("丁", "丙", "東", "台"),
     "甲「戊は裏に」": _put("甲", "戊", "裏", "台"),
     "鐘が鳴った。": [(1, "鐘", "NOUN", 3, "nsubj", "鐘"), (2, "が", "ADP", 1, "case", "が"), (3, "鳴る", "VERB", 0, "ROOT", "鳴っ"), (4, "。", "PUNCT", 3, "punct", "。")],
     "丙の問": [(1, "丙", "NOUN", 3, "nsubj", "丙"), (2, "は", "ADP", 1, "case", "は"), (3, "どこ", "PRON", 0, "ROOT", "どこ"), (4, "？", "PUNCT", 3, "punct", "？")],
     "戊の問": [(1, "戊", "NOUN", 3, "nsubj", "戊"), (2, "は", "ADP", 1, "case", "は"), (3, "どこ", "PRON", 0, "ROOT", "どこ"), (4, "？", "PUNCT", 3, "punct", "？")]}
parse = lambda s: [tuple(t) for t in S[s]]


def _feed(*lines, state=None):
    st = state or T.new()
    n = len(st["記録"])
    for i, s in enumerate(lines):
        st = T.receive(st, dict(ID=str(n + i + 1), 文=s), parse)
    return st


def test_two_reports_split_then_independent_support_gives_preference_without_erasing():
    st = _feed("甲「丙は東に」", "乙「丙は西に」", "甲「戊は裏に」")
    r = T.read(st, "丙の問", parse)
    assert r["状態"] == T.SPLIT and r["答え"] == [] and [c["場所"] for c in r["候補"]] == ["東の台", "西の台"]
    assert abs(r["候補"][0]["支持"] - 1) < 0.05 and abs(r["候補"][1]["支持"] - 1) < 0.05 and r["最近の報告"] == "西の台"
    st2 = _feed("丁「丙は東に」", state=st)
    r2 = T.read(st2, "丙の問", parse)
    assert r2["状態"] == T.HAVE and r2["答え"] == ["東の台"] and abs(r2["候補"][0]["支持"] - 2) < 0.05 and abs(r2["候補"][1]["支持"] - 1) < 0.05
    assert [x["話者"] for x in r2["候補"][0]["出典"][0]["行"]] == ["甲", "丁"] and len(r2["候補"]) == 2
    assert T.read(st, "丙の問", parse) == r                         # 読んでも、後から足しても、元の状態は変わらない
    assert T.read(st2, "戊の問", parse)["状態"] == T.ONE and T.read(st2, "戊の問", parse)["答え"] == ["裏の台"]


def test_same_speaker_repeat_is_not_counted_and_speaker_is_not_an_item():
    st = _feed("甲「丙は東に」", "乙「丙は西に」", "甲「丙は東に」")
    r = T.read(st, "丙の問", parse)
    assert r["状態"] == T.SPLIT and st["記録"][-1]["刻み"][0]["した事"].startswith("数えない")
    assert sorted(st["鍵"]) == [("丙", "東の台"), ("丙", "西の台")]


def test_waiting_fades_the_preference_but_keeps_the_candidates():
    st = _feed("甲「丙は東に」", "乙「丙は西に」", "丁「丙は東に」", "鐘が鳴った。")
    assert st["記録"][-1]["刻み"][0]["した事"] == "時間だけ進めた"
    near, far = T.read(T.wait(st, 16), "丙の問", parse), T.read(T.wait(st, 4096), "丙の問", parse)
    assert near["状態"] == T.HAVE and far["状態"] == T.SPLIT and len(far["候補"]) == 2
    assert far["候補"][0]["支持"] < 0.2 and far["刻み"] == near["刻み"] + 4080
    s = T.summary(st)
    assert s["刻み"] == 4 and len(s["鍵"]) == 2 and s["半減期"] == [1.0, 38.4, 1024.0]


def test_runner_points_with_waits_and_independent_branches():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import i49zzzzz_think_wave_run as R
    spec = dict(初期=["甲「丙は東に」", "乙「丙は西に」"], 初期の問い=["丙の問"], 分岐=dict(A=["丁「丙は東に」"], C=[]), 問い=["丙の問"],
                後の入力=["鐘が鳴った。"], 未見=dict(U=["甲「戊は裏に」"]), 未見の問い=["戊の問"], 未見の元=["A"])
    o = R.observe(spec, [0, 16, 4096], T, parse)
    assert list(o) == ["初期", "A・直後", "A・後の入力の後", "A・直後から 16 刻み待った後", "A・直後から 4096 刻み待った後",
                       "C・直後", "C・後の入力の後", "C・直後から 16 刻み待った後", "C・直後から 4096 刻み待った後", "A・U"]
    st = lambda k: o[k]["問い"]["丙の問"]["状態"]
    assert [st("初期"), st("A・直後"), st("A・後の入力の後"), st("A・直後から 16 刻み待った後"), st("A・直後から 4096 刻み待った後")] == \
        [T.SPLIT, T.HAVE, T.HAVE, T.HAVE, T.SPLIT]
    assert st("C・直後") == T.SPLIT and o["C・直後"]["問いの前の状態"]["刻み"] == 2 and o["A・直後"]["問いの前の状態"]["刻み"] == 3
    assert o["A・U"]["問い"]["戊の問"]["答え"] == ["裏の台"] and o["初期"]["問いの前の状態"]["刻み"] == 2
