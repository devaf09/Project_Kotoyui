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
