"""名詞句の先の規則のテスト（解析器なし、係り受けを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_np_dst_run as T  # noqa: E402

TOKS = [(1, "9", "NUM", 2, "nummod", "9"), (2, "日", "NOUN", 10, "obl", "日"), (3, "に", "ADP", 2, "case", "に"),
        (4, "、", "PUNCT", 2, "punct", "、"), (5, "鉢", "NOUN", 7, "nmod", "鉢"), (6, "の", "ADP", 5, "case", "の"),
        (7, "中", "NOUN", 10, "obl", "中"), (8, "へ", "ADP", 7, "case", "へ"), (9, "本", "NOUN", 10, "obj", "本"),
        (11, "を", "ADP", 9, "case", "を"), (10, "入れる", "VERB", 0, "ROOT", "入れ"), (12, "た", "AUX", 10, "aux", "た")]


def test_np_dst():
    assert T.np_dst(TOKS, "中") == "鉢の中"
    assert T.np_dst(TOKS, "本") == "本"
    assert T.np_dst(TOKS, None) is None


def test_read_rec_rule3():
    assert T.read_rec(TOKS, True)["先"] == "鉢の中"


def test_run_shapes_with_empty_parse():
    r = T.run(lambda s: [])
    assert list(r["組"]) == ["現状", "記録だけ", "問いだけ", "両方"]
    assert r["組"]["両方"]["合計"]["既出"]["問い"] == 12 and r["組"]["両方"]["合計"]["追加"]["問い"] == 4
