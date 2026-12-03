"""I49zzzzz 段 9 の続き（掲示板 #172、未確認の時に一度だけ聞き返す）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_askback as K  # noqa: E402


def test_counts():
    r = K.measure()
    a = r[K.BRANCHES[1]]["群ごと"]
    assert a["明示"]["質問回数"] == 0 and a["定型句"]["質問回数"] == 0 and a["定型句"]["根拠なく付いた"] == 2
    for k in ("言い換え", "名指しなし", "両方に言及して一方を尋ねる"):
        assert a[k]["正しく付いた"] == 6 and a[k]["質問回数"] == 6
    for b in (K.BRANCHES[2], K.BRANCHES[3]):
        assert r[b]["群ごと"]["名指しなし"]["未確認"] == 6


def test_answer_not_read_before_arrival():
    import i49zzzzz_attach as A
    row = next(x for x in A.world2() if x["照会の種類"] == "名指しなし")
    assert K.run(row, K.BRANCHES[1], now=K.T_ANSWER - 1)["付けた"] is None
