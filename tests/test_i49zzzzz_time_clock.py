"""時刻の刻みの波 v0.1 の確かめ（架空の 1 文字の名）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_time_clock as C  # noqa: E402


def test_clock_is_near_for_close_times_and_reads_the_nearest_report():
    assert C.near(5, 5) == 1.0 and C.near(0, 1) > C.near(0, 5) > C.near(0, 400)
    m = C.Memory()
    m.put("丙", "表", 1)
    m.put("丙", "裏", 500)
    assert m.read("丙", 501)[0][0] == "裏" and m.read("丙", 2)[0][0] == "表"   # 古い報告も消えずに読める


def test_one_line_reads_today_and_yesterday():
    m = C.Line()
    m.put("丙", "表", C.line_no(1, 1, 2))
    m.put("丙", "裏", C.line_no(1, 2, 2))
    assert m.read("丙", C.line_no(2, 2, 2))[0][0] == "裏" and m.read("丙", C.line_no(2, 1, 2))[0][0] == "表"


def test_rates_kinds_keep_base_and_fast_is_sharper():
    assert abs(C.near_r(1, C.rates("基本")) - C.near(0, 1, C.V01_LINE_P)) < 1e-9
    assert C.near_r(1, C.rates("速い")) < C.near_r(1, C.rates("基本"))
    assert abs(C.near_r(1, C.rates("倍音"))) < 0.2
