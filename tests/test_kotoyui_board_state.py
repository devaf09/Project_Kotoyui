"""語板の状態の保存 v0.1 の確かめ（小さな手作りの語板）: 保存して読んだ物が、学び直した物と同じ答えを出す。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "past"))
import i48ak_teach as AK  # noqa: E402
import kotoyui_board_state as ST  # noqa: E402
from test_i48ap_ar import model  # noqa: E402

KEYS = [("先生", "NOUN"), ("散歩", "NOUN"), ("行く", "VERB")]


def scores(m):
    xs = AK.made_items(m.S, KEYS, None)
    fic = m.who.fiction(KEYS)
    return [m.gap_scores(KEYS, x, fic) for x in xs]


def same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, np.ndarray):
        return np.array_equal(a, b)
    return a == b


def test_save_load_same_answers(tmp_path):
    m = model()
    before = scores(m)
    p = str(tmp_path / "board.pkl")
    meta = ST.save(m, p)
    assert meta["バイト"] == os.path.getsize(p) and meta["単位"] == len(m.units) and "pg.W" in meta["配列"]
    m2 = ST.load(p, m.S, m.fill)
    assert m2.S is m.S and m2.fill is m.fill and m2.who.S is m.S
    assert np.array_equal(m2.pg.W, m.pg.W) and np.array_equal(m2.who.B, m.who.B) and m2.beta == m.beta
    assert m2.who._w == {} and same(scores(m2), before)
    assert same(scores(m), before)                          # 保存は元を変えない


def test_loaded_keeps_learning(tmp_path):
    """読んだ物に続きを教えられ、教えた分だけ変わる（保存したファイルは変わらない）。"""
    m = model()
    p = str(tmp_path / "board.pkl")
    ST.save(m, p)
    before = scores(m)
    m2 = ST.load(p, m.S, m.fill)
    n = len(m2.units)
    keys, gaps = AK.made_sentence("猫", "散歩")
    m2.teach_unit(("と", "続き", keys, gaps))
    m2.refresh()
    assert len(m2.units) > n and len(m.units) == n
    assert same(scores(ST.load(p, m.S, m.fill)), before)


def test_check_catches_changed_file(tmp_path):
    m = model()
    p = str(tmp_path / "board.pkl")
    ST.save(m, p)
    with open(p, "ab") as fo:
        fo.write(b"x")
    try:
        ST.load(p, m.S, m.fill)
        assert False
    except AssertionError as e:
        assert "一覧と違う" in str(e)
