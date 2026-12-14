"""別の題材の小試験の形のテスト（解析は通さず、どの文にも同じ語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ledger_entry_other_run as R  # noqa: E402

PLAN = [(1, "x", "NOUN", 3, "obj", "x"), (2, "を", "ADP", 1, "case", "を"), (3, "移す", "VERB", 0, "ROOT", "移す")]


def test_lines_and_copies_run_and_missing_fields_are_pending():
    res = R.run({"元": "p", "先": "q"}, lambda s: PLAN)
    assert len(res["文"]) == 10 and len(res["写し"]) == 6
    step = res["写し"]["数字の移動"]["段"][0]
    assert step["結果"] == "保留" and "日" in step["足りない"]
