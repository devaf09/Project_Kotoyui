"""I49zzzp: 文から状態を読んで、状態の表に入れる（作り物の対で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzp_state_text as P  # noqa: E402
from test_i49zzzo import _world  # noqa: E402


def test_fit_guess_and_empty():
    m = P.fit(["全部付いた", "全部入れた", "途中まで", "入れかけ"], ["完了", "完了", "進行中", "進行中"])
    assert P.guess(m, "全部しまった") == "完了" and P.guess(m, "まだ途中") == "進行中"
    assert P.guess(P.fit([], []), "何か") is None


def test_rotate_is_a_permutation_and_moves():
    xs = list(range(10))
    r = P.rotate(xs)
    assert sorted(r) == xs and all(a != b for a, b in zip(xs, r))


def test_text_state_solves_made_pairs_and_null_falls():
    qs, aux = _world()
    for m in P.METHODS:
        _check(P.measure(qs, aux)[m])


def _check(r):
    real, null = r["本番"], r["確かめの世界"]
    assert real["採点用"]["状態の表"]["両方当たり"] == 6
    assert real["採点用"][P.TEXT]["両方当たり"] == 6          # 状態の言い方が対をまたいで同じなので、当たる
    w = "作業の状態"
    assert real["状態の当たり"][w]["当たりの割合"] > null["状態の当たり"][w]["当たりの割合"]
    assert null["採点用"][P.TEXT]["両方当たり"] < 6
    assert real["状態の当たり"][w]["行"] == 72


def test_pred_only_replaces_state_columns():
    qs, aux = _world(2)
    pred, _ = P.predict(qs, aux)
    assert all(set(v) == set(P.COLS) for v in pred.values())


def test_near_and_center_have_no_small_class_pull():
    """見た事の無い文で、行の少ない状態へ寄らない（出やすさの比は寄る）。"""
    texts = ["あいうえお"] * 9 + ["かきくけこ"]
    ys = ["多い"] * 9 + ["少ない"]
    tg = [P.K.grams(x) for x in texts]
    assert P.guess_near(tg, ys, "さしすせそ") == "多い"
    assert P.guess_center(P.centers(tg, ys), "さしすせそ") == "多い"


def test_breakdown_by_condition_and_confusion():
    qs, aux = _world()
    r = P.measure(qs, aux)[P.METHODS[2]]["本番"]
    by = r["採点用"][P.TEXT]["条件ごと"]
    assert by == {"未完了に戻る": dict(問の数=12, 当たり=12, 同点=0, 外れ=0, 対の数=6, 両方当たり=6)}
    cf = r["状態の当たり"]["作業の状態"]["取り違え"]
    assert sum(cf.values()) == 72 and cf["完了→完了"] == 12
