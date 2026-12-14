"""否定の比べの読み出しの形のテスト（解析は通さず、どの文にも同じ語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import kotoyui_negation_run as N  # noqa: E402
from test_i49_ledger_entry import NEGS  # noqa: E402


def test_negated_move_is_recorded_only_when_negation_is_ignored():
    res = N.run({"物": "x", "人": "z"}, lambda s: NEGS)
    assert res["読み"]["否定を見ない"]["文ごと"]["S3"]["表"]["結果"] == "保留"  # 日が無いので
    assert res["読み"]["否定を見る"]["文ごと"]["S3"]["読み"]["否定"] == ["ぬ"]
