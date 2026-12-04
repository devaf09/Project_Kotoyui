"""I49zzzzz 段 9 の続き（掲示板 #194 の (a)、固定点 #195: 開発列 Z を全部に通す、出典の入れ替え）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_rollback4 as R  # noqa: E402

M = R.measure()
C = R.CELLS


def _z(d):
    return [d[c] for c in C]


def test_worlds_and_inputs():
    w, i = M["世界"], M["入力"]
    assert [_z(w[k]["Z"]) for k in R.B.WORLDS] == [[0, 2, 0, 0], [0, 2, 0, 0], [0, 0, 0, 2], [0, 2, 0, 0], [2, 0, 0, 0]]
    assert [_z(i[k]["Z"]) for k in R.B.INPUTS] == [[0, 2, 0, 0], [0, 2, 0, 0], [2, 0, 0, 0], [2, 0, 0, 0], [0, 2, 0, 0], [0, 2, 0, 0]]
    assert [i[k]["足した発話"] for k in R.B.INPUTS] == [0, 0, 2, 2, 2, 0]
    assert all(v["正しい訂正が壊れた"] == 0 for v in list(w.values()) + list(i.values())) and M["元の記録が不変"]
    assert all(v["Z"][C[2]] == 0 for v in list(w.values()) + list(i.values()))       # 現在値 0 の保留は出ない


def test_cross_matches_guard_b_and_conflict_matches_k():
    x = M["検査1"]
    assert (sum(v["再発"] for v in x.values()), sum(v["取り逃し"] for v in x.values())) == (4, 0)
    ref = R.R2.measure_cross()
    assert all(x[k]["再発"] == ref[k][R.R2.COLS1[1]]["再発"] and x[k]["取り逃し"] == ref[k][R.R2.COLS1[1]]["取り逃し"] for k in x)
    c, old = M["検査2"], R.R2.measure_conflict()
    for k in R.R2.INPUTS2:
        assert c[k]["Z"]["欄"][C[0]] == old[k][R.R2.COLS2[0]]["訂正と同じ解釈"]
        assert c[k]["Z+K"]["欄"][C[0]] == old[k][R.R2.COLS2[1]]["訂正と同じ解釈"] and c[k]["Z+K"]["欄"][C[3]] == old[k][R.R2.COLS2[1]]["競合の印"]
    assert set(c[R.R2.INPUTS2[2]]["Z+K"]["食い違いの欄"].values()) == {R.R2.CONFLICT_SOLVED}


def test_swapped_source_damage():
    s = M["入れ替え"]
    get = lambda k: (s[k]["対象側に残った誤った訂正"], s[k]["無関係側で壊れた正しい訂正"], s[k]["競合の印"])
    assert [get(k) for k in R.SWAP] == [(0, 0, 0), (2, 2, 0), (2, 0, 0)]
