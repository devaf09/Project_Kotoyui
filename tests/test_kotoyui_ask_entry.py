"""聞き返しの入口 v0 の形のテスト（解析は使わず、読みを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_entry_run as T  # noqa: E402

R = lambda 物, 先, 日, 実行=True: dict(物=物, 元=None, 先=先, 日=日, 実行=実行)  # noqa: E731


def test_entry_opens_only_missing_thing_same_place_day():
    L, rows = T.build([R(None, "籠", 2), R(None, "鞄", 2), R(None, "籠", 1), R(None, "籠", 2, False), R(None, "籠", None), R("傘", "籠", 2)])
    e = T.entry(L, rows, T.Q_HAND)
    assert e["開いた"] == [1]
    assert e["表の答え"] == [dict(ID="S-6", 物="傘")]
    assert T.score(e["開いた"], [1], [5]) == dict(開くべき=[1], 開いた=[1], 余分=[], 取りこぼし=[], 境界で開いた=[], 境界で開かない=[5])


def test_question_from_reading():
    assert T.q_from_reading(R(None, "籠", 2)) == dict(日=2, 先="籠", 欄="物")
    assert T.q_from_reading(R("何", "籠", 2)) is None
    assert T.q_from_reading(R(None, None, None)) is None
    assert T.entry(*T.build([R(None, "籠", 2)]), None)["開いた"] == []
