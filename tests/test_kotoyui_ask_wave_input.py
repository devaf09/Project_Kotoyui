"""状況波に届く入力の切り分けの道具の形のテスト（選んだ値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_wave_input_run as T  # noqa: E402


def test_questions_differ_by_one_char():
    a, b = T.Q["缶"], T.Q["籠"]
    assert len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def test_run_shapes():
    r = T.run()
    assert set(r["例"]) == set(T.REPLIES) and set(r["対"]) == set(T.PAIRS)
    for v in r["例"].values():
        assert set(v["順"]) == set(T.ORDERS)
