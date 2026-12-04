"""I49zzzzz P0-B の続き（掲示板 #284: 照応を外から渡す上限診断）の確かめ。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b22 as B  # noqa: E402


def test_same_and_pick():
    assert B.same_num(["ab", "ab"]) == 1.0 and B.same_num(["ab", "cd"]) == 0.0
    assert abs(B.same_key(["ab", "ab"]) - 1.0) < 1e-5 and B.same_key(["ab", "cd"]) < 0.5
    p = B.pick(["x1", "x1"], {"甲": ["ab", "ab"], "乙": ["ab", "cd"]}, B.same_num)
    assert p["選んだ過去"] == "甲"
    p = B.pick(["x1", "x1"], {"甲": ["ab", "ab"], "乙": ["cd", "cd"]}, B.same_num)
    assert p["選んだ過去"] == B.HOLD
