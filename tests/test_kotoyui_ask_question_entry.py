"""問いの入口の診断の道具の形のテスト（空の解析だけ。値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_question_entry_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.ASKS) == 16 and len(T.HAND) == 5 and len(T.SCENE) == 2
    assert all(len(v) == 3 and len(v[2]) == 3 for v in T.ASKS.values())


def test_stage_names():
    assert T.stage(dict(問い=False)) == "1 問いと見ない"
    assert T.stage(dict(問い=True, 保留="述語が取れない")) == "2 述語"
    assert T.stage(dict(問い=True, 保留="問われた位置が取れない")) == "3 問われた位置"
    assert T.stage(dict(問い=True, 欄="物", 保留=None)) == "通った"


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["問い"]) == set(T.ASKS) and set(r["別枠"]) == set(T.HAND)
    assert all("段" in v and "取れた" in v for v in r["問い"].values())
    ls = T.lines_of(r)
    assert len(ls) == 1 + len(T.ASKS) + len(T.HAND)
