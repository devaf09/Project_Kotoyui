"""訂正と移動の入口の読み出しの形のテスト（解析は通さず、語の並びを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_correction_entry_run as CE  # noqa: E402

NMOD = [(1, "1", "NUM", 3, "compound", "1"), (2, "日", "NOUN", 3, "compound", "日"), (3, "目", "NOUN", 4, "nmod", "目"),
        (4, "x", "NOUN", 6, "nsubj", "x"), (5, "は", "ADP", 4, "case", "は"), (6, "ある", "VERB", 0, "ROOT", "あり")]


def test_day_word_outside_slot_is_reported_with_its_attachment():
    res = CE.run({"物": "x", "入れ物A": "y"}, lambda s: NMOD)
    assert len(res["文"]) == len(CE.LINES)
    d = res["文"][0]["日の語"][0]
    assert d["欄に在る"] is False and d["掛かり先の掛かり方"] == "nmod"
    assert res["文"][0]["解析"][3][1] == "物A"
