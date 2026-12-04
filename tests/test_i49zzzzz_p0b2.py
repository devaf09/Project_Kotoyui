"""I49zzzzz P0-B の続き（掲示板 #204、固定点 #205: 言い換えた問いから目的の記録を引けるか）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_p0b2 as B  # noqa: E402

M = B.measure()
S, G = B.METHODS
ONE, TIE, OTHER = "1 位単独正解", "首位同点", "別記録が単独 1 位"


def test_eight_probes_and_four_checks_apart():
    for m in B.METHODS:
        rows = M["検索"][m]
        assert sum(not r["動作確認"] for r in rows) == 8 and sum(r["動作確認"] for r in rows) == 4
        assert M["まとめ"][f"{m}・原文"][ONE] == 4 and M["側の読み"][m]["読みの数"] == 56


def test_once_counted_retrieval():
    assert M["まとめ"][f"{S}・ア"][ONE] == 4 and M["まとめ"][f"{G}・ア"][ONE] == 4
    assert (M["まとめ"][f"{S}・イ"][ONE], M["まとめ"][f"{S}・イ"][TIE], M["まとめ"][f"{S}・イ"][OTHER]) == (1, 0, 3)
    assert (M["まとめ"][f"{G}・イ"][ONE], M["まとめ"][f"{G}・イ"][TIE], M["まとめ"][f"{G}・イ"][OTHER]) == (2, 2, 0)
    assert all(abs(r["点差"]) < 0.06 for r in M["検索"][S] if r["番号"].endswith("イ"))


def test_side_reading_separates_lucky_matches():
    s, g = M["側の読み"][S], M["側の読み"][G]
    assert s["位置を外から与えて側が正しい"] == g["位置を外から与えて側が正しい"] == 56
    assert s["区分ごとの数"] == {"正しい記録を選んだ": 35, "別記録を選んだが側だけ一致": 11, "別記録を選び側も違う": 10}
    assert g["区分ごとの数"] == {"正しい記録を選んだ": 42, "検索同点で保留": 14}


def test_split_check_matches_complex():
    assert M["C と C' の未丸め得点の最大絶対差"] < 1e-5
