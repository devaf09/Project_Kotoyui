"""出どころの読み v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_source_wave as SW  # noqa: E402

T = SW.T


def _put(who, item, place_mod, place):
    return [(1, who, "NOUN", 8, "dep", who), (2, item, "NOUN", 8, "nsubj", item), (3, "は", "ADP", 2, "case", "は"),
            (4, place_mod, "NOUN", 6, "nmod", place_mod), (5, "の", "ADP", 4, "case", "の"), (6, place, "NOUN", 8, "obl", place),
            (7, "に", "ADP", 6, "case", "に"), (8, "ある", "VERB", 0, "ROOT", "ある"), (9, "。", "PUNCT", 8, "punct", "。")]


S = {"甲「丙は表に」": _put("甲", "丙", "表", "台"), "乙「丙は裏に」": _put("乙", "丙", "裏", "台"), "丁「丙は表に」": _put("丁", "丙", "表", "台"),
     "丁「見た」": [(1, "丁", "NOUN", 2, "dep", "丁"), (2, "見る", "VERB", 0, "ROOT", "見"), (3, "。", "PUNCT", 2, "punct", "。")],
     "丁「甲の話を読む」": [(1, "丁", "NOUN", 6, "dep", "丁"), (2, "甲", "NOUN", 4, "nmod", "甲"), (3, "の", "ADP", 2, "case", "の"),
                     (4, "話", "NOUN", 6, "obj", "話"), (5, "を", "ADP", 4, "case", "を"), (6, "読む", "VERB", 0, "ROOT", "読む"),
                     (7, "。", "PUNCT", 6, "punct", "。")],
     "丁「己に聞いた。己も甲から聞いた」": [(1, "丁", "NOUN", 4, "dep", "丁"), (2, "己", "NOUN", 4, "obl", "己"), (3, "に", "ADP", 2, "case", "に"),
                              (4, "聞く", "VERB", 0, "ROOT", "聞い"), (5, "。", "PUNCT", 4, "punct", "。"), (6, "己", "NOUN", 10, "nsubj", "己"),
                              (7, "も", "ADP", 6, "case", "も"), (8, "甲", "NOUN", 10, "obl", "甲"), (9, "から", "ADP", 8, "case", "から"),
                              (10, "聞く", "VERB", 0, "ROOT", "聞い"), (11, "。", "PUNCT", 10, "punct", "。")],
     "丁「見ない」": [(1, "丁", "NOUN", 2, "dep", "丁"), (2, "見る", "VERB", 0, "ROOT", "見"), (3, "ない", "AUX", 2, "aux", "ない"),
                 (4, "。", "PUNCT", 2, "punct", "。")],
     "丙の問": [(1, "丙", "NOUN", 3, "nsubj", "丙"), (2, "は", "ADP", 1, "case", "は"), (3, "どこ", "PRON", 0, "ROOT", "どこ"), (4, "？", "PUNCT", 3, "punct", "？")]}
parse = lambda s: [tuple(t) for t in S[s]]
Q = "丙の問"


def _run(mode, *lines):
    st = SW.new(mode)
    for i, s in enumerate(lines):
        st = SW.receive(st, dict(ID=str(i + 1), 文=s), parse)
    return st, SW.read(st, Q, parse)


def test_own_observation_counts_as_an_independent_source_in_both_modes():
    for mode in SW.MODES:
        st, r = _run(mode, "甲「丙は表に」", "乙「丙は裏に」", "丁「見た」", "丁「丙は表に」")
        assert r["状態"] == T.HAVE and r["答え"] == ["表の台"] and abs(r["候補"][0]["支持"] - 2) < 0.05 and abs(r["支持の比"] - 2) < 0.05
    assert st["説明"]["丁"]["読み"]["出どころ"] == ["丁"] and [x["出どころ"] for x in r["候補"][0]["出典"][0]["行"]] == ["甲", "丁"]


def test_quotation_is_not_a_new_vote_but_the_speaker_count_control_counts_it():
    st, r = _run("出どころ", "甲「丙は表に」", "乙「丙は裏に」", "丁「甲の話を読む」", "丁「丙は表に」")
    assert r["状態"] == T.SPLIT and r["答え"] == [] and abs(r["候補"][0]["支持"] - 1) < 0.05 and abs(r["支持の差"]) < 0.05
    assert st["記録"][-1]["刻み"][0] == dict(組=["丙", "表の台"], 出どころ="甲", した事="数えない（同じ出どころ）")
    assert r["候補"][0]["場所の行"] == ["1", "4"] and len(r["候補"][0]["出典"][0]["行"]) == 1          # 行は候補に残り、票だけ増えない
    assert _run("話者", "甲「丙は表に」", "乙「丙は裏に」", "丁「甲の話を読む」", "丁「丙は表に」")[1]["状態"] == T.HAVE


def test_chain_of_hearsay_goes_back_to_the_first_source():
    st, r = _run("出どころ", "甲「丙は表に」", "乙「丙は裏に」", "丁「己に聞いた。己も甲から聞いた」", "丁「丙は表に」")
    ex = st["説明"]["丁"]["読み"]
    assert ex["鎖"] == [["己", "甲"]] and ex["出どころ"] == ["甲"] and r["状態"] == T.SPLIT


def test_unknown_source_keeps_the_candidate_and_the_reason_without_counting():
    st, r = _run("出どころ", "甲「丙は表に」", "乙「丙は裏に」", "丁「見ない」", "丁「丙は表に」")
    assert st["説明"]["丁"]["読み"]["状態"] == SW.UNKNOWN and r["状態"] == T.SPLIT and len(r["候補"]) == 2
    assert r["候補"][0]["不明の出典"] == [dict(ID="4", 話者="丁", 説明の行="3", 理由="数えられる述語なし")]
    _, r2 = _run("出どころ", "乙「丙は裏に」", "丁「見ない」", "丁「丙は表に」")
    zero = [c for c in r2["候補"] if c["場所"] == "表の台"][0]
    assert zero["支持"] == 0 and r2["支持の比"] is None and r2["状態"] == T.HAVE                   # 分母 0 の比は未定義


def test_explanation_is_used_only_for_the_very_next_line():
    _, r = _run("出どころ", "甲「丙は表に」", "丁「甲の話を読む」", "乙「丙は裏に」", "丁「丙は表に」")
    assert r["状態"] == T.HAVE and [x["説明の行"] for x in r["候補"][0]["出典"][0]["行"]] == [None, None]
