"""点ごとの差の診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_diff_points_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.LATERS) == 8 and T.LATERS["再掲"][0] == T.FIRST


def test_diff_keeps_direction():
    assert T.diff("a", "a") == "同じ" and T.diff("a", "b") == "違う"
    assert T.diff(None, "a") == "初報に無い" and T.diff(["a"], []) == "後の報に無い" and T.diff([], None) == "両方に無い"


def test_time_points_on_hand_made_rows():
    # x の y、… v : 頭 y は数を直に持たないので時刻の語。数を直に持つ頭は時刻の語に成らない。
    a = [(1, "3", "NUM", 2, "nummod", "3"), (2, "d", "NOUN", 3, "nmod", "d"), (3, "y", "NOUN", 4, "obl", "y"), (4, "v", "VERB", 0, "ROOT", "v")]
    b = [(1, "3", "NUM", 2, "nummod", "3"), (2, "d", "NOUN", 3, "obl", "d"), (3, "v", "VERB", 0, "ROOT", "v")]
    pa, pb = T.time_points(a), T.time_points(b)
    assert pa["時刻の語"] == ["y"] and pa["時の句"] == ["3dy"]
    assert pb["時刻の語"] == [] and pb["時の句"] == ["3d"]
    assert T.diff(pa["時刻の語"], pb["時刻の語"]) == "後の報に無い" and T.diff(pa["時の句"], pb["時の句"]) == "違う"


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["組"]) == set(T.LATERS) and set(r["数え"]) == {"句の文字", "時刻の語", "時刻の語＋句そのもの", "完全一致（現行）"}
    assert len(T.lines_of(r)) == 9
