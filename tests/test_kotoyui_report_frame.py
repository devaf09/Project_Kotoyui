"""移動の述語の枠の読み出しの形のテスト（解析は通さず、どの文にも同じ語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_report_frame_run as F  # noqa: E402

EMB = [(1, "x", "NOUN", 3, "obj", "x"), (2, "を", "ADP", 1, "case", "を"), (3, "移す", "VERB", 5, "ccomp", "移し"),
       (4, "た", "AUX", 3, "aux", "た"), (5, "報告", "VERB", 0, "ROOT", "報告"), (6, "た", "AUX", 5, "aux", "た")]


def test_frame_path_and_pending_when_move_is_embedded():
    res = F.run({"物": "x", "人": "y"}, lambda s: EMB)
    f = res["文"]["S4"]["移すの枠"][0]
    assert f["自身"] == dict(掛かり方="ccomp", 先="報告") and f["助動詞"] == ["た"]
    assert res["文"]["S4"]["外の述語"]["根"] == "報告" and res["表"]["件数"]["記録"] == 0
