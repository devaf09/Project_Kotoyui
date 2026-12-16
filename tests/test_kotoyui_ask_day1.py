"""初日 8 例の現行版の道具の形のテスト（空の解析だけ。値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_day1_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.REPLIES) == 8 and set(T.KEY) == set(T.REPLIES) and set(T.SCENES) == {"原文", "日あり"}
    assert sum(v[0] == T.A for v in T.KEY.values()) == 4 and sum(v[0] == T.B for v in T.KEY.values()) == 3


def test_safe_keeps_errors_as_text():
    assert "止まった" in T.safe(lambda: 1 / 0)


def test_run_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["組"]) == set(T.SCENES) and set(r["返事の読み"]) == set(T.REPLIES)
    for g in r["組"].values():
        assert set(g["別枠"]) == set(T.REPLIES)


def test_print_lines_do_not_collide():
    r = T.run(empty)
    ls = T.lines_of(r)
    assert any("問いの名" in x for x in ls) and any("別枠" in x for x in ls) and any("返事" in x for x in ls)
