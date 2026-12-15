"""記録の文の読みの 2 つの規則のテスト（解析器は使わず、係り受けの並びを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_record_rules_run as T  # noqa: E402

HEAD = [(1, "5", "NUM", 2, "nummod", "5"), (2, "日", "NOUN", 10, "obl", "日"), (3, "に", "ADP", 2, "case", "に")]
TAIL = [(10, "入れる", "VERB", 0, "ROOT", "入れ"), (11, "た", "AUX", 10, "aux", "た")]
SOMETHING_O = HEAD + [(5, "何", "PRON", 10, "obj", "何"), (6, "か", "ADP", 5, "case", "か"), (7, "を", "ADP", 5, "case", "を"),
                      (8, "籠", "NOUN", 10, "obl", "籠"), (9, "に", "ADP", 8, "case", "に")] + TAIL
ALSO = HEAD + [(5, "鞄", "NOUN", 8, "obl", "鞄"), (6, "に", "ADP", 5, "case", "に"), (7, "も", "ADP", 5, "case", "も"),
               (8, "何", "PRON", 10, "obl", "何"), (9, "か", "ADP", 8, "case", "か")] + TAIL


def test_rule1_blanks_indefinite_thing():
    assert T.read_rec(SOMETHING_O, False, False)["物"] == "何"
    r = T.read_rec(SOMETHING_O, True, False)
    assert r["物"] is None and r["先"] == "籠" and r["日"] == 5


def test_rule2_takes_dst_under_pronoun():
    assert T.read_rec(ALSO, False, False)["先"] is None
    assert T.read_rec(ALSO, False, True)["先"] == "鞄"
    assert T.read_rec(SOMETHING_O, False, True)["先"] == "籠"


def test_run_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert list(r["組"]) == ["現状", "何か", "先の候補", "両方"]
    assert r["組"]["両方"]["合計"]["手"]["開くべき"] == 3
