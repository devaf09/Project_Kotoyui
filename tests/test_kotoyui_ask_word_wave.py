"""入力の単位と演算の切り分けの道具の形のテスト（空の解析だけ。値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_word_wave_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_same_material_as_498():
    assert len(T.REPLIES) == 8 and len(T.Q) == 2


def test_empty_items_give_flat_wave():
    assert T.wave_of([]).shape == (T.DIMS,)


def test_run_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["例"]) == set(T.REPLIES) and set(r["対"]) == set(T.PAIRS)
    keys = {"%s・%s" % (u, o) for u in T.UNITS for o in T.OPS}
    for v in r["例"].values():
        assert set(v["組"]) == keys
    assert set(r["作りの確かめ"]) == {"要素の差の一番大きい値", "近さの差の一番大きい値"}
