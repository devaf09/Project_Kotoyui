"""出典から原文へ戻る診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_source_back_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.LATERS) == 5 and len(T.RELATION) == 10


def test_decisions():
    assert T.by_dst(["a", "a"]) == "再報" and T.by_dst(["a", "b"]) == "食い違いの候補"
    assert T.by_source(["a", "b"], "a") == "具体化" and T.by_source(["a", "b"], "c") == "食い違い"
    assert T.by_source(["a"], "a") == "再報" and T.by_source(["a"], "b") == "食い違い" and T.by_source([], "a") == "決めない"


def test_candidates_on_hand_made_rows():
    # 手で組んだ行: p か q に v（p は動詞の品詞でも拾う）、d は v に掛かるが助詞が違う
    toks = [(1, "p", "VERB", 6, "obl", "p"), (2, "か", "ADP", 1, "case", "か"), (3, "q", "NOUN", 6, "obl", "q"), (4, "に", "ADP", 3, "case", "に"),
            (5, "d", "NOUN", 6, "obj", "d"), (6, "v", "VERB", 0, "root", "v"), (7, "を", "ADP", 5, "case", "を")]
    assert [c["語"] for c in T.dst_candidates(toks)] == ["p", "q"]


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert len(r["組"]) == 10 and set(r["数え"]) >= {"現行", "先の一致だけ", "出典も再参照", "参照した行の数"}
    assert len(T.lines_of(r)) == 11
