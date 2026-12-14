"""語板の状態の保存 v0.1 の確かめ（小さな手作りの語板）: 保存して読んだ物が、学び直した物と同じ答えを出す。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "past"))
import i48ak_teach as AK  # noqa: E402
import kotoyui_board_state as ST  # noqa: E402
import i48ab_long_grain as G  # noqa: E402
import i48ad_lookahead as AD  # noqa: E402
from test_i48ab_long_grain import CB, FB, sent  # noqa: E402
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


def fresh():
    """材料から作り直した S と fill（学びの間に振られた番号は持っていない）。"""
    S = G.AttrSpace(CB, G.Func(FB), 256, bands=("B", "C", "D"))
    fill = AD.Fill(S)
    for n in ("犬", "猫", "友達", "先生") * 3:
        fill.see(sent(n))
    return S, fill


def test_load_into_rebuilt_space(tmp_path):
    """v0.2: 作り直した S で読んでも同じ点（番号の表を戻す）。番号の順をわざと変えた S でも同じ。"""
    m = model()
    before = scores(m)
    p = str(tmp_path / "board.pkl")
    meta = ST.save(m, p)
    assert meta["番号の数"] == len(m.S.idx) > 0
    S, fill = fresh()
    m2 = ST.load(p, S, fill)
    assert m2.S is S and S.idx == m.S.idx and same(scores(m2), before)
    S3, fill3 = fresh()
    S3.attrs("行く", "VERB"), S3.attrs("散歩", "NOUN")       # 学びと違う順で先に番号が振られた S
    try:
        ST.load(p, S3, fill3)
        ok = S3.idx == m.S.idx
    except AssertionError as e:
        ok = "違う番号" in str(e)
    assert ok
    S4, fill4 = fresh()
    fill4.toks.clear()
    try:
        ST.load(p, S4, fill4)
        assert False
    except AssertionError as e:
        assert "詰め物の表" in str(e)
