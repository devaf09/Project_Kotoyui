"""拾う所から差までの診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_search_to_diff_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_layout_rotates_and_keeps_source_first():
    a, b = T.layout(0, "x"), T.layout(1, "x")
    assert a[0] == b[0] == (T.FIRST, "照会元") and [r for _, r in a] != [r for _, r in b]
    assert sorted(r for _, r in a) == sorted(r for _, r in b) and len(T.layout(8, None)) == 3


def test_pick_four_modes_on_hand_made_rows():
    src = dict(ID="S-1", 物="小 x", 日=3, 中心の語="x")
    rows = [dict(ID="S-2", 物="小 x", 日=3, 中心の語="x"), dict(ID="S-3", 物="x", 日=3, 中心の語="x"),
            dict(ID="S-4", 物="小 x", 日=2, 中心の語="x"), dict(ID="S-5", 物="y", 日=3, 中心の語="y")]
    p = T.pick(src, rows)
    assert p["完全一致・絞らない"] == ["S-2", "S-4"] and p["完全一致・絞る"] == ["S-2"]
    assert p["中心の語・絞らない"] == ["S-2", "S-3", "S-4"] and p["中心の語・絞る"] == ["S-2", "S-3"]


def test_back_check_on_hand_made_rows():
    fr = dict(日=3, 先="k", 中心の語="x", 時の句=["3日のa"])
    assert T.back_check(fr, dict(日=3, 入れ物="k", 物="小 x")) == dict(日=True, 先=True, 物が中心の語を含む=True, 時の句が日の数を含む=True)
    assert T.back_check(dict(fr, 時の句=[]), dict(日=2, 入れ物="k", 物="y"))["時の句が日の数を含む"] is None


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert len(r["組"]) == 9 and T.CONTROL in r["組"] and set(T.MODES) <= set(r["数え"])
    assert len(T.lines_of(r)) == 10
