"""要る情報が初めて抜けた段の物差しの道具の形のテスト（解析器なし）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_loss_stage_run as T  # noqa: E402


def test_material_sizes():
    assert [len(T.ROWS[k]) for k in "UVW"] == [5, 7, 6]
    assert [len(T.ASKS[k]) for k in "UVW"] == [8, 8, 8]
    assert len(T.HAND) == 15 and len(T.HAND14) == 17
    assert not set(T.HAND) & set(T.HAND14)


def test_row_loss():
    t = T._r("手帳", "鍋の中", 10, True)
    r = dict(物="手帳", 先="中", 日=10, 実行=True, 否定=[])
    assert T.row_loss(r, t, ("物", "先", "日", "実行", "否定")) == [dict(欄="先", 読み="中", 原文="鍋の中")]
    assert T.row_loss(dict(物="", 先="瓶", 日=11, 実行=True, 否定=["ない"]), T._r(None, "瓶", 11, True), ("物", "否定")) == \
        [dict(欄="否定", 読み=True, 原文=False)]


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert list(r["組"]) == ["規則1〜2", "規則1〜3"]
    a = r["組"]["規則1〜2"]["合計"]
    assert a["問い"] == 24 and a["未対応"] == 1 and a["分母"] == 23 and a["段0_物の名が無い"] == 5
    assert r["組"]["規則1〜3"]["合計"]["問い"] == 8
    assert r["組"]["規則1〜2"]["問い"]["U8"]["初めて抜けた段"] == "未対応"
    assert set(r["照合"]) == {"記入例10問", "先に埋めた14問"}
