"""手の区切りと自動のまとまりの比べの道具の形のテスト（空の解析だけ。値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_auto_clause_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.TEXTS) == 12 and set(T.HAND_CUT) == set(T.TEXTS)
    for k, t in T.TEXTS.items():
        assert 0 < T.HAND_CUT[k] < len(t)


def test_hand_cut_points_at_clause_start():
    for k, t in T.TEXTS.items():
        assert t[T.HAND_CUT[k]] in T.NAMES


def test_run_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["例"]) == set(T.TEXTS)
    for v in r["例"].values():
        assert set(v["対象"]) == set(T.NAMES)
