"""栞・番号の結び v0.1 の確かめ（架空の文）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_bindnum as N  # noqa: E402

EV = [dict(出典="a", 文="早朝に北門で甲が鍋を置いた。"), dict(出典="b", 文="深夜に南口で乙が鍋を置いた。")]
T1, T2 = {"a": 17, "b": 83}, {"a": 83, "b": 17}


def test_b0_and_w_pick_same_source_and_number_flips_on_swap():
    u = "早朝に北門で鍋を置いた方は丙です。"
    x, y = N.b0(EV, T1, u), N.b0(EV, T2, u)
    assert x["一位"] == ["a"] and x["一位の番号"] == [17] and y["一位の番号"] == [83] and x["点差"] > 0
    p, q = N.w(EV, T1, u), N.w(EV, T2, u)
    assert p["一位"] == [17] and p["一位の出典"] == ["a"] and q["一位"] == [83] and q["一位の出典"] == ["a"] and p["点差"] > 0


def test_r2_reference_and_ranks():
    r = N.r2(EV, T1, 83)
    assert r["一位"] == ["b"] and r["点差"] < 0
    rows = N._rank([("x", 0.5), ("y", 0.5), ("z", 0.1)])
    assert [(t["順位"], t["同点の数"]) for t in rows] == [(1, 2), (1, 2), (3, 1)]


def test_run_shape():
    rows = N.run({"g": EV}, {"t": T1}, [dict(ID="G", 文="鍋を置いた方は丙です。")])
    assert [r["ID"] for r in rows] == ["G", "R2:a", "R2:b"]


def test_same_text_twice_b0_ties_and_w_tie_only_for_same_query():
    ev = [dict(出典="a", 文="甲が鍋を置いた。"), dict(出典="b", 文="甲が鍋を置いた。")]
    x = N.b0(ev, T1, "鍋を置いた方は丙です。")
    assert x["生の点差"] == 0.0 and x["一位"] == ["a", "b"] and x["一位の番号"] == [17, 83]
    same = N.w(ev, T1, "甲が鍋を置いた。")
    assert abs(same["生の点差"]) < 1e-5
    p, q = N.w(ev, T1, "鍋を置いた方は丙です。"), N.w(ev, T2, "鍋を置いた方は丙です。")
    assert abs(p["生の点差"] + q["生の点差"]) < 1e-5 and p["一位"] == q["一位"]
