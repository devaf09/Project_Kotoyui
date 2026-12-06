"""栞・属性の表 v0.1 の確かめ。解析器の代わりに手で書いた語の並び（架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_armband as A  # noqa: E402


def wear(t, a, pa, b, pb, time_on_second=False):
    """「t、a は pa の章を着け、b は pb の章を着けた。」"""
    toks = [(1, t, "NOUN", 8, "obl", t), (2, a, "NOUN", 8, "nsubj", a), (3, "は", "ADP", 2, "case", "は"),
            (4, pa, "NOUN", 6, "nmod", pa), (5, "の", "ADP", 4, "case", "の"), (6, "章", "NOUN", 8, "obj", "章"), (7, "を", "ADP", 6, "case", "を"),
            (8, "着ける", "VERB", 15, "advcl", "着け"),
            (9, b, "NOUN", 15, "nsubj", b), (10, "は", "ADP", 9, "case", "は"),
            (11, pb, "NOUN", 13, "nmod", pb), (12, "の", "ADP", 11, "case", "の"), (13, "章", "NOUN", 15, "obj", "章"), (14, "を", "ADP", 13, "case", "を"),
            (15, "着ける", "VERB", 0, "ROOT", "着け")]
    if time_on_second:
        toks[0] = (1, t, "NOUN", 15, "obl", t)
    return toks


def ask(t, p):
    """「t、p の章を着けていた人物は誰ですか。」"""
    return [(1, t, "NOUN", 5, "obl", t), (2, p, "NOUN", 4, "nmod", p), (3, "の", "ADP", 2, "case", "の"), (4, "章", "NOUN", 5, "obj", "章"),
            (5, "着ける", "VERB", 6, "acl", "着け"), (6, "人物", "NOUN", 8, "nsubj", "人物"), (7, "は", "ADP", 6, "case", "は"), (8, "誰", "PRON", 0, "ROOT", "誰")]


S = {"s1": wear("早", "甲", "縞", "乙", "無地"), "s2": wear("早", "甲", "縞", "乙", "縞"), "s3": wear("早", "甲", "縞", "乙", "無地", True),
     "s4": wear("遅", "乙", "縞", "甲", "無地"),
     "q早": ask("早", "縞"), "q遅": ask("遅", "縞"), "qx": [(1, "誰", "PRON", 0, "ROOT", "誰")]}
parse = lambda s: [tuple(t) for t in S[s]]


def item(*sents, q="q早", n=None):
    return dict(id="K", 本文=[dict(id=str(i + 1), 文=s) for i, s in enumerate(sents)], 問い=[dict(id="問", 既読=n or len(sents), 文=q)])


def one(it, cond="T"):
    return A.run_item(it, parse, cond)[0]


def test_rows_keep_empty_time_and_no_names_given():
    r = A.rows(A.O.word_table(parse("s1")), "1")
    assert [(x["主"], x["修飾"], x["添え"]) for x in r] == [(["甲"], ["縞"], ["早"]), (["乙"], ["無地"], [])]


def test_one_many_and_empty_time():
    assert one(item("s1"))["状態"] == "1 つ" and one(item("s1"))["主"] == ["甲"]
    assert one(item("s2"))["主"] == ["甲"] and one(item("s2"))["時点が空の行"][0]["主"] == ["乙"]
    r = one(item("s3"))
    assert r["状態"] == "時点の欄が空の行だけ" and r["主"] == [] and r["時点が空の行"][0]["主"] == ["甲"] and r["選択"] == "しない"


def test_read_limit_and_time_mismatch():
    assert one(item("s1", "s4", q="q遅", n=1))["状態"] == "該当 0"
    r = one(item("s1", "s4", q="q遅"))
    assert r["主"] == ["乙"] and [x["出典"] for x in r["時点が違う行"]] == ["1"]


def test_no_pattern_and_condition_n():
    assert one(item("s1", q="qx"))["状態"] == "問いから型が出ない"
    r = one(item("s1"), "N")
    assert r["結果"] == "未接続" and "表" not in r and set(r["語の表"]) == {"1"}
