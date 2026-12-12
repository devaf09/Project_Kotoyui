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


def test_point_reads_integer_before_and_wave_nearest():
    import kotoyui_time_core as T
    reps = [("丙", "表", 1), ("丙", "横", 7)]
    assert T.point(reps, "丙", 0, "整数")["答え"] is None
    assert T.point(reps, "丙", 6, "整数")["答え"] == "表"
    assert T.point(reps, "丙", 1, "波")["答え"] == "表"
    assert T.point(reps, "丙", 7, "波")["根拠の行"] == [7]
    assert T.point(reps, "丁", 3, "波")["答え"] is None


def test_point_sign_drops_later_reports_from_the_overlapped_wave():
    import kotoyui_time_core as T
    reps = [("丙", "表", 1), ("丙", "横", 7)]
    assert T.point_sign(reps, "丙", 0)["答え"] is None
    r = T.point_sign(reps, "丙", 6)
    assert r["答え"] == "表" and r["除いた"] == ["横"]
    assert T.point_sign(reps, "丙", 7)["答え"] == "横"
