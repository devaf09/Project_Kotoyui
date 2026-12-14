"""391 節の道具（出来事の日の入口の読み出し）の形だけを見るテスト。解析は通さない。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_day_entry_run as T  # noqa: E402

N = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄")


def test_examples_and_order():
    assert T.ORDER == ("一", "二", "三", "四")
    assert T.EXAMPLES["二"] == T.EXAMPLES["一"][::-1]
    assert T.fill(T.EXAMPLES["四"][1], N) == "6日目に物Aを鞄へ移す予定です。"
    assert T.fill(T.EXAMPLES["三"][0], N) == "6日目の報告です。"
    assert [T.fill(q, N)[:4] for q in T.QUESTIONS] == ["4日目に", "6日目に"]


def test_word_set():
    ex, order, qs = T.SETS["言い方"]
    assert order == ("①", "②", "③", "④", "⑤") and len(ex["⑤"]) == 1
    assert T.fill(ex["④"][1], N) == "5日目の報告です。昨日、物Aを鞄へ移しました。"
    assert T.fill(qs[0], N) == "物Aは昨日どこにありましたか？"
    assert T.has_mark("三日後") and T.has_mark("その翌日") and not T.has_mark("鞄")
