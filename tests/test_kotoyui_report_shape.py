"""道の形の混ぜ過ぎと分け過ぎの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_report_shape_run as R  # noqa: E402
from test_kotoyui_report_source import DIRECT, relay  # noqa: E402


def parse(s):
    return relay("司書") if s.startswith("司書は") and "という" in s else DIRECT


def test_undated_rows_split_every_sentence_and_report_one_is_split():
    res = R.run({"物": "x", "人": "p"}, parse)
    assert res["混ぜ過ぎの行"] == {}  # 手の語の並びには日が無く、1 文ずつの行に成る
    assert "報1" in res["分け過ぎの報告"]
    assert res["組の数え"]["違う行で同じ報告"] == 1 and not res["報告番号を読みに渡したか"]


def test_no_ni_variant_replaces_only_t1_t2():
    seen = []
    R.run({"物": "x", "人": "p"}, lambda s: seen.append(s) or parse(s), dict(R.LINES, **R.NO_NI))
    assert any(s.startswith("pは朝、") for s in seen) and not any("朝に" in s for s in seen)
    assert sum("という" in s for s in seen) == 2
