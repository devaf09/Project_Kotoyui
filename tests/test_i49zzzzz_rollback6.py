"""I49zzzzz 段 9 の続き（掲示板 #198、固定点 #199: 記録の鍵だけを替える、漏れを項ごとに分ける）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_rollback6 as R  # noqa: E402

M = R.measure()
Q, I = R.R5.KEYS


def test_terms_rebuild_the_readout():
    assert M[Q]["まとめ"]["再現の最大残差"] < 1e-4 and M[I]["まとめ"]["再現の最大残差"] < 1e-4
    assert M[Q]["まとめ"]["引いた波と足し直した波で側が違う"] == 0 and M[I]["まとめ"]["引いた波と足し直した波で側が違う"] == 0


def test_key_swap_once_counted_numbers():
    assert (M[Q]["まとめ"]["側が違う"], M[I]["まとめ"]["側が違う"]) == (4, 0)
    assert M[Q]["八本の内積"]["別の記録の同じ側の最大"] > 0.25 and M[I]["八本の内積"]["非対角の最大"] < 0.1
    assert M[Q]["八本の内積"]["同じ記録の反対側の最大"] == M[I]["八本の内積"]["同じ記録の反対側の最大"]      # 側の波は替えていない
    assert M[I]["まとめ"]["非対象の読み出しの変化の最大"] < 0.2 and 1.8 < M[I]["まとめ"]["対象の読み出しの変化の最大"] < 1.9
    assert len(M["問い鍵で側が違った記録を 2 つの鍵で"]) == 4 and all(not f[I]["側が違う"] for f in M["問い鍵で側が違った記録を 2 つの鍵で"])


def test_ties_listed_separately():
    assert len(M[Q]["同点"]) == 2 and len(M[I]["同点"]) == 2
    assert all(abs(r["差"]) < 0.2 for r in M[I]["同点"]) and all(abs(r["差"]) > 0.4 for r in M[Q]["同点"])
