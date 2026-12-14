"""否定の言い方の読み出しの形のテスト（解析は通さず、どの文にも同じ語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_negation_forms_run as F  # noqa: E402
from test_i49_ledger_entry import NEGS  # noqa: E402


def test_negation_listed_with_its_head_and_both_readings_present():
    res = F.run({"物": "x"}, lambda s: NEGS)
    v = res["文"]["N1"]
    assert v["文の中の否定"][0]["付く語"] == "移す" and not v["否定を見る"]["読み"]["実行"]
    assert set(res["否定を見る"]["落とした記録"]) == {"A1", "A2"}  # 日が無いので
