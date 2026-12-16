"""問いの側の到達の診断の道具の形のテスト（空の解析と、手で組んだ行だけ。本物の文の値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_question_reach_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.TEXTS) == 21 and len(T.PASSED) == 8 and set(T.PASSED) <= set(T.TEXTS)


def test_reroot_and_path_on_hand_made_rows():
    # 手で組んだ行（a が x に掛かり、x が y に掛かり、y が根）
    toks = [(1, "a", "NOUN", 2, "obl", "a"), (2, "x", "VERB", 3, "acl", "x"), (3, "y", "NOUN", 0, "root", "y")]
    p, h = T.path_of(toks, toks[0])
    assert h[0] == 2 and p == [["a", "obl"]]
    sub = T.reroot(toks, toks[1])
    assert [t[0] for t in sub] == [1, 2] and sub[1][3] == 0 and sub[1][4] == "root"
    assert T.path_of(toks, toks[2])[1] is None


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["文"]) == set(T.TEXTS) and sum(v["文"] for v in r["合計"].values()) == 21
    assert len(T.lines_of(r)) == 22
