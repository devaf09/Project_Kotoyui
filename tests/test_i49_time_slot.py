"""時の欄 v0.1 の形のテスト（解析は通さず、語の並びを手で渡す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49_time_slot as TS  # noqa: E402

FIRST = [(1, "1", "NUM", 3, "compound", "1"), (2, "日", "NOUN", 3, "compound", "日"), (3, "目", "NOUN", 11, "obl", "目"), (4, "に", "ADP", 3, "case", "に"),
         (5, "物", "NOUN", 6, "compound", "物"), (6, "a", "NOUN", 11, "obj", "A"), (7, "を", "ADP", 6, "case", "を"),
         (8, "入れ物", "VERB", 9, "compound", "入れ物"), (9, "a", "NOUN", 11, "obl", "A"), (10, "に", "ADP", 9, "case", "に"),
         (11, "入れる", "VERB", 0, "ROOT", "入れ"), (12, "ます", "AUX", 11, "aux", "まし"), (13, "た", "AUX", 11, "aux", "た"), (14, "。", "PUNCT", 11, "punct", "。")]
REPORT = [(1, "5", "NUM", 3, "compound", "5"), (2, "日", "NOUN", 3, "compound", "日"), (3, "目", "NOUN", 5, "nmod", "目"), (4, "の", "ADP", 3, "case", "の"),
          (5, "報告", "NOUN", 0, "ROOT", "報告"), (6, "です", "AUX", 5, "cop", "です"), (7, "。", "PUNCT", 5, "punct", "。"),
          (8, "昨日", "ADV", 11, "advmod", "昨日"), (9, "鞄", "NOUN", 11, "obl", "鞄"), (10, "へ", "ADP", 9, "case", "へ"), (11, "移す", "VERB", 0, "ROOT", "移し")]
RIGHT = [(1, "右", "NOUN", 3, "obl", "右"), (2, "に", "ADP", 1, "case", "に"), (3, "移す", "VERB", 0, "ROOT", "移し")]


def test_number_phrase_keeps_both_candidates():
    r = TS.read_line(1, FIRST)
    s = {x["句"]: x for x in r["欄"]}
    assert s["1日目"]["候補"] == ["時", "場所"] and s["1日目"]["形の合図"] == ["数"]
    assert s["入れ物A"]["候補"] == ["場所"] and s["1日目"]["確定した日"] == "未解決"
    assert r["予定か実行か"][0]["根"] == "入れる" and r["予定か実行か"][0]["付く語"] == ["まし", "た"]


def test_report_day_is_separate_and_adverb_gets_bases():
    first = TS.read_line(1, FIRST)
    r = TS.read_line(2, REPORT, [first])
    assert [x["句"] for x in r["報告の日"]] == ["5日目"]
    s = {x["句"]: x for x in r["欄"]}
    assert "5日目" not in s and s["昨日"]["候補"] == ["時"] and s["昨日"]["形の合図"] == ["副詞"]
    b = s["昨日"]["基準の候補"]
    assert [e["行"] for e in b["先の出来事"]] == [1] and b["報告の日"][0]["句"] == "5日目" and b["発話の日"]


def test_plain_place_is_not_time():
    s = TS.read_line(1, RIGHT)["欄"]
    assert s[0]["句"] == "右" and s[0]["候補"] == ["場所"] and "基準の候補" not in s[0]


def test_condition_from_acl_verb():
    """v0.2: 「物Aを移した翌日」の 移した を基準の条件に残し、同じ述語・同じ目的語の先の出来事だけを合う行にする。"""
    l1 = [(1, "物", "NOUN", 2, "compound", "物"), (2, "a", "NOUN", 4, "obj", "A"), (3, "を", "ADP", 2, "case", "を"), (4, "移す", "VERB", 0, "ROOT", "移し")]
    l2 = [(1, "手紙", "NOUN", 3, "obj", "手紙"), (2, "を", "ADP", 1, "case", "を"), (3, "移す", "VERB", 0, "ROOT", "移し")]
    q = [(1, "物", "NOUN", 2, "compound", "物"), (2, "a", "NOUN", 4, "obj", "A"), (3, "を", "ADP", 2, "case", "を"),
         (4, "移す", "VERB", 6, "acl", "移し"), (5, "た", "AUX", 4, "aux", "た"), (6, "翌日", "NOUN", 9, "obl", "翌日"),
         (7, "どこ", "PRON", 9, "obl", "どこ"), (8, "に", "ADP", 7, "case", "に"), (9, "ある", "VERB", 0, "ROOT", "あり")]
    a = TS.read_line(1, l1)
    b = TS.read_line(2, l2, [a])
    assert a["出来事"] == [dict(述語="移す", 物=["物A"], 日の句=[])] and b["出来事"][0]["物"] == ["手紙"]
    r = TS.read_line("問い", q, [a, b])
    s = [x for x in r["欄"] if "時" in x["候補"]][0]
    c = s["基準の条件"][0]
    assert c["述語"] == "移す" and c["物"] == ["物A"] and c["原文"] == "物Aを移した"
    assert [e["行"] for e in c["条件に合う先の出来事"]] == [1]
