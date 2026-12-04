"""I49zzzzz 段 9 の続き（掲示板 #188、固定点 #189: 言い直しと再観察・競合・点差の照合）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_rollback2 as R  # noqa: E402


def test_cross_once_counted_numbers():
    r = R.measure_cross()
    again = lambda k: [r[k][c]["再発"] for c in R.COLS1]
    miss = lambda k: [r[k][c]["取り逃し"] for c in R.COLS1]
    assert again("同じ人・言い直し・元が見える") == [2, 0, 0, 0] and again("同じ人・言い直し・判別不能") == [2, 2, 0, 0]
    assert again("別人・言い直し・元が見える") == [2, 0, 0, 0] and again("別人・言い直し・判別不能") == [2, 2, 2, 2]
    assert miss("同じ人・再観察・元が見える") == [0, 0, 2, 0] and miss("同じ人・再観察・判別不能") == [0, 0, 2, 2]
    assert miss("別人・再観察・元が見える") == [0, 0, 0, 0] and miss("別人・再観察・判別不能") == [0, 0, 0, 0]
    assert all(x["別件が変わった"] == 0 for v in r.values() for x in v.values())
    for who in R.WHO:      # 判別不能の対は入力が同じなので、どの列も 再発 + 取り逃し が 2 以上
        for c in R.COLS1:
            assert r[f"{who}・言い直し・判別不能"][c]["再発"] + r[f"{who}・再観察・判別不能"][c]["取り逃し"] >= (2 if who == R.WHO[0] else 2)


def test_conflict_once_counted_numbers():
    r = R.measure_conflict()
    get = lambda k, c, f: r[k][c][f]
    a1, a2, a3, a4, a5 = R.INPUTS2
    Rc, K = R.COLS2
    assert (get(a1, Rc, "訂正と同じ解釈"), get(a1, K, "訂正と同じ解釈"), get(a1, K, "競合の印")) == (2, 0, 2)
    assert get(a2, Rc, "訂正と同じ解釈") == 2 and get(a2, K, "訂正と同じ解釈") == 2 and get(a2, K, "競合の印") == 0
    assert (get(a3, K, "途中で競合に成った"), get(a3, K, "競合の印"), get(a3, K, "訂正と同じ解釈")) == (2, 0, 2)
    assert set(get(a3, K, "食い違いの欄").values()) == {R.CONFLICT_SOLVED}
    assert get(a4, K, "競合の印") == 0 and get(a4, K, "訂正と同じ解釈") == 0 and get(a4, Rc, "訂正と同じ解釈") == 0
    assert (get(a5, Rc, "訂正と同じ解釈"), get(a5, K, "競合の印")) == (2, 2)
    for k in R.INPUTS2:
        for c in R.COLS2:
            assert r[k][c]["別件が変わった"] == 0 and r[k][c]["反証の出典が残った"] == 2
        assert r[k][K]["受け入れた根拠"] == r[k][Rc]["受け入れた根拠"]          # 競合でも根拠としては受け入れて記録する


def test_audit_numbers_are_recorded_as_measured():
    a = R.audit()
    assert (a["状態"], a["読んだ全部と食い違う"], a["反証を除いた物と食い違う"], a["符号まで食い違う"]) == (72, 10, 22, 4)
