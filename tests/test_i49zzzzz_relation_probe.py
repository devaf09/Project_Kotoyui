"""関係の窓口 v0.1（補助付き診断）の確かめ（架空の名印）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_relation_probe as P  # noqa: E402

IND = [dict(個体="品1a", 語="品1"), dict(個体="品2a", 語="品2"), dict(個体="品1b", 語="品1")]
RULE = [dict(種類=P.KIND_ROLE, 元="器甲", 先="役1", 行=1), dict(種類=P.KIND_ROLE, 元="器乙", 先="役2", 行=1)]
POUR = [dict(種類=P.KIND_IN, 元="器甲", 先="品1a", 行=2), dict(種類=P.KIND_IN, 元="器乙", 先="品2a", 行=2)]
SWAP = [dict(種類=P.KIND_IN, 元="器甲", 先="品2a", 行=2), dict(種類=P.KIND_IN, 元="器乙", 先="品1a", 行=2)]
CHANGE = [dict(種類=P.KIND_ROLE, 元="器甲", 先="役2", 行=3)]


def ans(rel, target, at):
    it = dict(ID="x", 個体=IND, 関係=rel, 問い=dict(対象=target, 時点=at))
    return {m: P.decide(it, m)["答え"] for m in P.MODES}


def test_all_modes_follow_the_swap():
    assert set(ans(RULE + POUR, "品1a", 2).values()) == {"役1"} and set(ans(RULE + POUR, "品2a", 2).values()) == {"役2"}
    assert set(ans(RULE + SWAP, "品1a", 2).values()) == {"役2"} and set(ans(RULE + SWAP, "品2a", 2).values()) == {"役1"}


def test_no_rule_is_undetermined_in_all_modes():
    it = dict(ID="x", 個体=IND, 関係=POUR, 問い=dict(対象="品1a", 時点=2))
    assert {P.decide(it, m)["状態"] for m in P.MODES} == {P.NONE}


def test_only_word_tags_leak_to_another_individual():
    assert ans(RULE + POUR, "品1b", 3) == {"固定": None, "付直": None, "語": "役1", "板": None}


def test_after_a_change_fixed_tags_keep_the_old_value_and_history_answers_the_past():
    rel = RULE + POUR + CHANGE
    assert ans(rel, "品1a", 3) == {"固定": "役1", "付直": "役2", "語": "役2", "板": "役2"}
    assert set(ans(rel, "品1a", 2).values()) == {"役1"}
    assert set(ans(rel, "品2a", 3).values()) == {"役2"}
    d = P.decide(dict(ID="x", 個体=IND, 関係=rel, 問い=dict(対象="品1a", 時点=3)), "板")
    assert d["根拠"] == [dict(値="役2", 根拠の行=[3, 2])]
    assert P.run([dict(ID="x", 個体=IND, 関係=rel, 問い=dict(対象="品1a", 時点=3))])["与えた関係の数"] == {"x": 5}
