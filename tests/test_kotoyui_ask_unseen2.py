"""先に固定した未見の文の道具の形のテスト（解析器は使わず、空の並びを渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_unseen2_run as T  # noqa: E402


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert list(r["組"]) == ["現状", "両方"]
    v = r["組"]["両方"]
    assert len(v["問い"]) == 8 and v["合計"]["手"]["開くべき"] == 3 and v["合計"]["問いの読み"]["問いの成立"] == 0
    assert all(x["読み"]["否定"] == [] for x in v["行"])
