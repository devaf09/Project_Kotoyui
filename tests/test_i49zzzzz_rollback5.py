"""I49zzzzz 段 9 の続き（掲示板 #194 の (c)、固定点 #196: 波から対象の寄与を引く算術の確認）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_rollback5 as R  # noqa: E402

M = R.measure()


def test_subtract_once_equals_rebuild():
    s = M["まとめ"]
    assert s["記録の数"] == 28 and s["最大残差"] < 1e-5 and s["引いた波と足し直した波で側が違う"] == 0
    assert M["同点の最大残差"] < 1e-5


def test_readout_vs_numeric_reference_as_measured():
    # 測った事実（直していない）: 鍵の重なり（0.16〜0.25）の分、波の読み出しは数値参照と 28 記録中 4 記録で側が違う
    s = M["まとめ"]
    assert s["波と数値参照で側が違う"] == 4
    assert 2.4 < s["対象の読み出しの変化の最小"] <= s["対象の読み出しの変化の最大"] < 2.6 and 0.7 < s["非対象の読み出しの変化の最大"] < 0.9


def test_double_subtraction_and_ties_listed():
    assert all(v["読み出し"][1] < -1.5 and v["側"] == v["数値参照の側"] for v in M["二回引いた時"].values())
    assert all(v["数値参照"][0] == v["数値参照"][1] and v["足し直した側"] == v["引いた側"] for v in M["同点の別掲（寄与 1/2）"].values())
