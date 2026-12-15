"""未見の言い回しの問いの形のテスト（解析器は使わず、空の並びを渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_question_unseen_run as T  # noqa: E402


def test_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert len(r["問い"]) == 8 and r["件数"]["記録"] == 0
    t = r["合計"]
    assert t["手"]["問い"] == 8 and t["手"]["開くべき"] == 3
    assert t["問いの読み"]["問いの成立"] == 0 and t["問いの読み"]["取りこぼし"] == 3
    assert r["問い"]["U8 確認（未対応）"]["渡し方"]["手"]["問い"] is None
