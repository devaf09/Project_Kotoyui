"""I49zzzzz 段 9 の続き（掲示板 #166）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_reflect_wave as W  # noqa: E402


def test_experiences_reference_world():
    ex = W.experiences()
    assert [(e["記録"], e["結果"]) for e in ex] == [("訂正_甲", "支持"), ("訂正_乙", "支持"), ("誤修正の罠", "反証")]
    assert all(e["時刻"] < 3 for e in ex)


def test_limit_pair_gets_same_decision():
    r = W.measure()
    for m, v in r["方式"].items():
        a, b = v["行ごと"]["限界_今の用件"], v["行ごと"]["限界_別件"]
        assert a["読み直した"] == b["読み直した"]
        assert v["群ごと"]["限界の対"]["当たり"] == 1


def test_wave_separates_distinguishable_pair_only():
    r = W.measure()["方式"]
    assert r["問いの波"]["群ごと"]["区別できる対"]["当たり"] == 2
    assert r["文字の二つ組"]["群ごと"]["区別できる対"]["当たり"] == 2
    assert r["点差の組"]["群ごと"]["区別できる対"]["当たり"] == 1
    assert r["対照: 波で経験と結果の対応を回す"]["群ごと"]["区別できる対"]["当たり"] == 1
    assert r["問いの波"]["群ごと"]["語が同じで用件が違う"]["壊した"] == 1
