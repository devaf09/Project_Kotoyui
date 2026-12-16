"""入れ先の不足の診断の道具の形のテスト（空の解析と、手で渡す値だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_dst_gap_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.TEXTS) == 12 and all(v[0].startswith(T.HEAD) for v in T.TEXTS.values())


def test_decide_and_mark():
    assert T.decide("x", ["y"]) == ((T.SETTLE, "x"), (T.SETTLE, "x"))
    assert T.decide(None, ["y"]) == ((T.ASK, None), (T.SETTLE, "y"))
    assert T.decide(None, []) == ((T.ASK, None), (T.ASK, None))
    assert T.decide(None, ["b", "a"])[1] == (T.CONFIRM, ["a", "b"])
    assert T.mark((T.SETTLE, "x"), T.SETTLE, "x") == "合う"
    assert T.mark((T.SETTLE, "x"), T.ASK, None) == "誤確定"
    assert T.mark((T.SETTLE, "x"), T.CONFIRM, ["x", "y"]) == "誤確定"
    assert T.mark((T.ASK, None), T.SETTLE, "x") == "不要な質問"
    assert T.mark((T.ASK, None), T.CONFIRM, ["x", "y"]) == "見逃し"
    assert T.mark((T.ASK, None), T.ASK, None) == "合う"


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["文"]) == set(T.TEXTS) and all("決め方" in v for v in r["文"].values())
    assert sum(r["合計"]["既存だけ"].values()) == 12 and len(T.lines_of(r)) == 13
