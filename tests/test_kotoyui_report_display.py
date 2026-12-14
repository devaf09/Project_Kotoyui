"""報告の出典の並べ方の比べの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_report_display_run as D  # noqa: E402
from test_kotoyui_report_source import parse  # noqa: E402


def test_new_arrangement_splits_relays_from_direct_and_keeps_undated_apart():
    res = D.run({"物": "x", "人": "p"}, parse)
    assert res["旧"]["行の数"] == 1 and res["旧"]["混ざった行"] == 1
    assert res["新"]["行の数"] == 7  # 日が無いので 1 文ずつ
    assert res["新"]["混ざった行"] == 0 and res["分けられた行"] == 1
    assert res["再伝達の同定"]["再生がQ1と同じ行"] == []
