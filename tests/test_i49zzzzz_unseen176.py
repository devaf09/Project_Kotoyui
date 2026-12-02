"""I49zzzzz 段 9 の続き（掲示板 #176、別の書き手の未見の二日分）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_unseen176 as U  # noqa: E402


def test_once_counted_numbers():
    r = U.measure()
    one = r[U.CONDITIONS[0]]["比べ"]
    assert one[U.COMPARE[0]]["翌日"]["当たり"] == 2 and one[U.COMPARE[1]]["翌日"]["当たり"] == 2
    assert (one[U.COMPARE[2]]["翌日"]["当たり"], one[U.COMPARE[2]]["翌日"]["壊した"]) == (3, 0)
    assert (one[U.COMPARE[3]]["翌日"]["当たり"], one[U.COMPARE[3]]["翌日"]["壊した"]) == (2, 1)
    assert one[U.COMPARE[2]]["初日"]["正しい付与"] == 4 and one[U.COMPARE[2]]["初日"]["質問"] == 2
    for c in U.CONDITIONS[1:]:
        x = r[c]["比べ"][U.COMPARE[2]]
        assert x["初日"]["未確認"] == 2 and x["翌日"]["壊した"] == 2
        assert all(e["結果"] == "支持" for e in r[c]["経験"])


def test_answer_not_read_before_arrival():
    h = U.history(U.CONDITIONS[0], now=U.P.T_ASK)
    assert all(t["付けた"] is None for t in h["後報の行"] if t["正しい記録"].endswith("_Q"))
