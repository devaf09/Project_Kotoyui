"""否定の出所の確かめの道具の形のテスト（空の解析だけ。値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_neg_source_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed_and_answers_point_into_text():
    assert len(T.CASES) == 18
    for text, ans in T.CASES.values():
        assert len(ans) == 2
        for n, (ch, k, neg) in ans.items():
            assert n in text and 0 <= T.nth(text, ch, k) < len(text)


def test_state_rules():
    assert T.state_of([1], [9], True) == "裏付けなし"
    assert T.state_of(None, [9], True) == "読み 1 は空・読み 2 は文全体"
    assert T.state_of([1], [1], False) == "一致"
    assert T.state_of([1], [], False) == "食い違い"
    assert T.state_of(None, [], False) == "片方だけ"


def test_run_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["例"]) == set(T.CASES)
    assert set(r["数"]["印"]) == set(T.MARKS)
