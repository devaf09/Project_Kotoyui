"""後の報との関係の診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_later_report_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.FIRSTS) == 2 and len(T.LATERS) == 4 and len(T.RELATION) == 8
    assert sorted(set(T.RELATION.values())) == sorted(["具体化", "食い違い", "再報", "別日", "別物"])


def test_ka_words_on_hand_made_rows():
    toks = [(1, "a", "NOUN", 3, "nmod", "a"), (2, "か", "ADP", 1, "case", "か"), (3, "b", "NOUN", 0, "root", "b")]
    assert T.ka_words(toks) == [["a", "NOUN", "nmod"]]


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert len(r["組"]) == 8 and r["数え"]["既存の出力の形"]["種類"] >= 1
    assert len(T.lines_of(r)) == 9
