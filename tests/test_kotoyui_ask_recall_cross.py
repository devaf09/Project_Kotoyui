"""省略と時刻の交差の診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_recall_cross_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.LATERS) == 5 and T.FIRST.startswith("13日")


def test_core_and_mod_relation_on_hand_made_rows():
    toks = [(1, "m", "ADJ", 2, "acl", "m"), (2, "x", "NOUN", 4, "obj", "x"), (3, "を", "ADP", 2, "case", "を"), (4, "v", "VERB", 0, "root", "v")]
    assert T.core(toks) == dict(中心の語="x", 付く語=["m"])
    assert T.core([]) is None
    assert T.mod_relation(["a"], ["a"]) == "同じ" and T.mod_relation(["a"], []) == "片方に無い" and T.mod_relation(["a"], ["b"]) == "両方に在って違う"


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["組"]) == set(T.LATERS) and set(r["数え"]) >= {"表の 2 行目", "完全一致", "名付けたとした時"}
    assert len(T.lines_of(r)) == 6
