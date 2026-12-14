"""388 節の道具（虚部の符号の通用範囲）の形だけを見るテスト。範囲の結果そのものは見ない。"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sr", os.path.join(HERE, "..", "tools", "kotoyui_sign_range_run.py"))
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)
NAMES = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄")


def test_same_day_is_near_zero():
    rows = sr.sweep(NAMES, 2)
    z = [r for r in rows if r["差"] == 0][0]
    assert z["判定"] == "ほぼ0" and z["期待"] == "ほぼ0"


def test_expect_and_class():
    assert sr.expect(3) == "負" and sr.expect(-3) == "正" and sr.expect(0) == "ほぼ0"
    assert sr.cls(-0.2) == "負" and sr.cls(0.2) == "正" and sr.cls(sr.THETA) == "ほぼ0"


def test_deterministic_and_summary_shape():
    a, b = sr.run(NAMES, 3), sr.run(NAMES, 3)
    assert a == b
    s = a["場合"]["本体"]["近い範囲"]
    assert set(s) == {"前（差が正）", "後（差が負）"} and s["前（差が正）"]["数"] == 3
    assert a["場合"]["本体"]["遠い範囲"] is None
