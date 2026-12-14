"""時の欄と報告の経路の照らしの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_time_source_run as T  # noqa: E402

# 「朝に p は x を y へ 移す と 報告」: 朝 は 報告 に、y は 移す に
REP = [(1, "朝", "NOUN", 9, "obl", "朝"), (2, "に", "ADP", 1, "case", "に"), (3, "p", "NOUN", 9, "nsubj", "p"),
       (4, "x", "NOUN", 7, "obj", "x"), (5, "y", "NOUN", 7, "obl", "y"), (6, "へ", "ADP", 5, "case", "へ"),
       (7, "移す", "VERB", 9, "advcl", "移し"), (8, "と", "ADP", 7, "case", "と"), (9, "報告", "VERB", 0, "ROOT", "報告")]


def test_slot_on_report_side_and_question_flag():
    r = T.read(REP, "朝に、pは『xをyへ移した』と報告しました。")
    sides = {x["頭"]: x["側"] for x in r["時の欄"]}
    assert sides.get("朝") == "報告の側" and sides.get("y") == "出来事の側"
    assert not r["問いの文"] and r["報告の経路"]["伝達者"] == "p"
    assert T.read(REP, "xはどこにありましたか？")["問いの文"]
