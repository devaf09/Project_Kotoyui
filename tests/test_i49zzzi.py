"""I49zzzi（内面の波から先の文の向きを読む物差し）の部品の確かめ。作り物の世界だけを使う。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzi_ahead as A  # noqa: E402

D, K = 96, 5


def base(n, salt=0):
    """乱数を使わない、互いにほぼ直交する向き n 本。"""
    d = np.arange(D)[None, :]
    k = np.arange(1, n + 1)[:, None] + salt
    return A.unit(np.exp(2j * np.pi * ((k * (d + 1) * A.PHI) % 1.0) + 2j * np.pi * ((k * k * d * 0.37) % 1.0)))


def noise(T, size):
    t = np.arange(T)[:, None]
    d = np.arange(D)[None, :]
    return size * np.exp(2j * np.pi * ((t * 0.7548776662 + d * 0.5698402910 + t * d * A.PHI) % 1.0)) / np.sqrt(D)


def cycle_world(T=2400):
    """話題が 5 つ、決まった順に回る世界。先は、今の話題が分かれば読める。置くだけでは読めない。"""
    B = base(K)
    return A.unit(B[np.arange(T) % K] + noise(T, 0.6))


def stay_world(T=2400, L=40):
    """話題が L 文ずつ続き、次の話題は決まりが無い世界。置くだけで読める。移りでは読めない。"""
    B = base(60, salt=100)
    order = np.argsort((np.arange(T // L + 1) * A.PHI) % 1.0)
    return A.unit(B[order[np.arange(T) // L] % 60] + noise(T, 0.6))


def run(X, **kw):
    return A.measure(X, horizons=(1, 4), r=16, cands=50, points=300, **kw)


def test_ahead_is_sum_of_next():
    X = cycle_world(50)
    Y = A.ahead(X, 3)
    assert len(Y) == 47
    assert np.allclose(Y[10], A.unit(X[11] + X[12] + X[13]), atol=1e-5)


def test_auc():
    assert A.auc([3, 4], [1, 2]) == 1.0
    assert A.auc([1, 2], [3, 4]) == 0.0
    assert A.auc([1, 1], [1, 1]) == 0.5
    assert A.auc([], [1]) is None


def test_golden_skips():
    g = A.golden(100, 20, {5, 6, 7})
    assert len(g) == 20 and len(set(g)) == 20 and not {5, 6, 7} & set(g)


def test_cycle_world_needs_transition():
    r = run(cycle_world())["先"]["1"]
    assert r["向きの移り（文）"]["見分け"] > 0.8          # 同じ話題の別の文とは見分けられないので 1 にはならない
    assert r["今の文を置く"]["見分け"] < 0.5              # 次は必ず別の話題
    assert r["向きの移り（文）"]["近さ"] > r["今の文を置く"]["近さ"] + 0.3


def test_stay_world_persistence_is_enough():
    r = run(stay_world())["先"]["4"]
    assert r["今の文を置く"]["見分け"] > 0.85
    assert r["波 1 本"]["見分け"] > 0.85
    assert r["波 1 本"]["半減期"] < 64                     # 話題は 40 文で替わる。遅すぎる波は選ばれない
    assert r["波の混ぜ方"]["見分け"] >= r["器の全体"]["見分け"] - 0.02


def test_null_world_is_chance():
    r = run(A.shuffled(stay_world()))["先"]["1"]
    for k in A.NAMES:
        assert abs(r[k]["見分け"] - 0.5) < 0.08, (k, r[k])


def test_marks_give_boundary_auc():
    X = stay_world()
    marks = (np.arange(len(X)) % 40) == 0
    r = A.measure(X, marks=marks, horizons=(1,), r=16, cands=50, points=200)
    b = r["切れ目"]
    assert b["区切りの直後"] > 20
    assert b["見分け"]["今の文を置く"] > 0.95             # 話題が替わった文は、置いた物と合わない
    assert abs(b["見分け"]["平均の向き"] - 0.5) < 0.2


def test_free_run_leans_to_slow():
    X = stay_world(600)
    r = A.measure(X, horizons=(1, 4), r=8, cands=20, points=50)
    assert set(r["先"]) == {"1", "4"}
    assert r["測った所"] <= 60 and r["軸の数"] == 8


def test_outside_with_repeat_last_equals_persistence():
    r = A.measure_outside(stay_world(1200), A.repeat_last, horizons=(1, 4), r=16, cands=50, points=60, context=64)
    for h in ("1", "4"):
        a, b = r["先"][h]["外の仕組み（まとめて）"], r["先"][h]["今の文を置く（同じ軸の中）"]
        assert abs(a["見分け"] - b["見分け"]) < 1e-6 and abs(a["近さ"] - b["近さ"]) < 1e-4
        assert abs(r["内面の先の誤差の比"][h]["外の仕組み（まとめて）"] - 1.0) < 1e-6   # 置くだけ = 1


def test_outside_formula_beats_persistence_when_silent():
    X = stay_world(1200)
    r = A.measure_outside(X, A.repeat_last, horizons=(1, 4), r=16, cands=50, points=60, context=64)
    assert 0 < r["内面の先の誤差の比"]["4"]["式（入力なしで進める）"] < 5       # 数が出る事（入力が続く世界では 1 を下回るとは限らない）


def test_outside_cycle_forecaster_reads_cycle_world():
    def cyc(ctxs, H, joint):
        out = []
        for c in ctxs:
            c = np.asarray(c)
            out.append(np.stack([c[:, -K + (j % K)] for j in range(H)], axis=1))
        return out
    r = A.measure_outside(cycle_world(1200), cyc, horizons=(1,), r=16, cands=50, points=60, context=64)["先"]["1"]
    assert r["外の仕組み（まとめて）"]["見分け"] > 0.8
    assert r["今の文を置く"]["見分け"] < 0.5
