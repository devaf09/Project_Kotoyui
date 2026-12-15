"""語単位の入力の並べの道具の形のテスト（空の解析だけ。値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_word_input_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_questions_differ_by_one_char():
    a, b = T.Q["缶"], T.Q["籠"]
    assert len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def test_eight_replies_and_pairs():
    assert len(T.REPLIES) == 8
    for a, b in T.PAIRS.values():
        assert a in T.REPLIES and b in T.REPLIES


def test_run_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["例"]) == set(T.REPLIES) and set(r["対"]) == set(T.PAIRS)
    for v in r["例"].values():
        assert set(v["順"]) == set(T.ORDERS)
        for y in v["順"].values():
            assert set(y) == set(r["見方"])
