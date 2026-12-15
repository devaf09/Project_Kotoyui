"""問いの読み v0 の形のテスト（解析器は使わず、係り受けの並びを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_question_read_run as T  # noqa: E402

HEAD = [(1, "3", "NUM", 2, "nummod", "3"), (2, "日", "NOUN", 8, "obl", "日"), (3, "に", "ADP", 2, "case", "に")]
TAIL = [(8, "入れる", "VERB", 0, "ROOT", "入れ"), (9, "ます", "AUX", 8, "aux", "まし"), (10, "た", "AUX", 8, "aux", "た")]
KA = [(11, "か", "PART", 8, "mark", "か")]
KAGO = [(4, "籠", "NOUN", 8, "obl", "籠"), (5, "に", "ADP", 4, "case", "に")]


def test_what_and_whether_and_statement():
    what = HEAD + KAGO + [(6, "何", "PRON", 8, "obj", "何"), (7, "を", "ADP", 6, "case", "を")] + TAIL + KA
    q = T.read_q(what)
    assert q["問い"] and q["欄"] == "物" and q["値"] == dict(物=None, 先="籠", 日=3)
    whether = HEAD + KAGO + [(6, "何", "PRON", 8, "obl", "何"), (7, "か", "ADP", 6, "case", "か")] + TAIL + KA
    assert T.read_q(whether)["欄"] == "有無"
    assert T.read_q(HEAD + KAGO + [(6, "傘", "NOUN", 8, "obj", "傘"), (7, "を", "ADP", 6, "case", "を")] + TAIL)["問い"] is False


def test_answer_and_open():
    R = lambda 物, 先, 日: dict(物=物, 元=None, 先=先, 日=日, 実行=True)  # noqa: E731
    L, rows = T.E.build([R("傘", "籠", 3), R(None, "籠", 2)])
    assert T.answer(L, rows, dict(欄="物", 値=dict(物=None, 先="籠", 日=3)))["表からの回答"] == ["傘"]
    assert T.answer(L, rows, dict(欄="物", 値=dict(物=None, 先="籠", 日=2))) == dict(表からの回答="表に無い", 開いた=[2])
    assert T.answer(L, rows, dict(欄="日", 値=dict(物="傘", 先="籠", 日=None)))["表からの回答"] == [3]
    assert T.answer(L, rows, dict(欄="有無", 値=dict(物=None, 先="籠", 日=3)))["表からの回答"] == dict(有無="有り", 物=["傘"])
    assert T.judge(dict(欄="物", 値={}), dict(欄="有無", 値={}))["取り違え"] is True
