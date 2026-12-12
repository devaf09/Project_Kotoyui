"""時刻の核 v0.1 の確かめ（架空。解析は確かめ用の小さな物）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_time_core as T  # noqa: E402


def test_speech_pattern_and_item():
    assert T.SPEECH.match("甲「丙は表にある」") and not T.SPEECH.match("丙を上に入れた。")
    assert T.ITEM_Q.match("丙はどこ？").group(1) == "丙"


def test_memory_reads_latest_situation():
    core = T.TimeCore.__new__(T.TimeCore)
    m = core._memory([["丙", "上", 1], ["丙", "左", 2]])
    assert m.read("丙", 3)[0][0] == "左"


def test_registered_cores():
    import kotoyui_bot as B
    assert {"刻み", "刻み整数", "刻み先"} <= set(B.CORES)
