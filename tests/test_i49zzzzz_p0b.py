"""I49zzzzz P0-B（掲示板 #181・#201、固定点 #202: 表し方だけを替える）の確かめ。時間とピークは環境で変わるので固定しない。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_p0b as P  # noqa: E402

M = P.measure(timing=False)
L = M["列"]
C, C2, R, R2, SE, SK, X, G, ID = P.COLS


def test_same_questions_for_every_column():
    assert (M["設問"], M["同点の設問"]) == (28, 2)
    assert all(len(L[c]["行"]) == 28 and len(L[c]["同点の設問"]) == 2 for c in P.COLS)
    assert [c for c in P.COLS if L[c]["外から渡した情報"] != "なし"] == [SE, ID]


def test_once_counted_flips():
    assert [L[c]["判定が変わった"] for c in P.COLS] == [4, 4, 0, 0, 0, 0, 10, 0, 0]
    assert L[C]["変わった設問"] == L[C2]["変わった設問"] and M["C と C' の得点の最大差"] < 1e-4
    assert all(L[c]["完全な同点"] == 0 for c in P.COLS)


def test_ties_counted_apart_from_answers():
    sides = {c: [r["側"] for r in L[c]["同点の設問"]] for c in P.COLS}
    assert sides[C] == sides[R] == sides[R2] == sides[X] == [1, 1]
    assert sides[G] == [None, None] and sides[ID] == [1, 0]
    assert sides[SE] == sides[SK] == [None, 1] and abs(L[SE]["同点の設問"][1]["差"]) < 1e-6      # 微小な残差で側が決まった


def test_storage_is_counted_by_part():
    tot = {c: L[c]["保存量"]["合計"] for c in P.COLS}
    assert tot[C] == tot[C2] == tot[R] == tot[ID] == 65536 and tot[R2] == 32768
    assert L[C]["保存量"]["記憶"] == L[R]["保存量"]["記憶"] == 8192 and L[SE]["保存量"]["記憶"] == 32768
    assert tot[G] < 1000 < tot[C] < tot[SK] < tot[SE] < tot[X]
