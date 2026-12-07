"""栞・担い手の読み出し v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_role as R  # noqa: E402


def _put(side, item="札"):
    # 甲が 丙<item> を <side> の 台 に置いた。
    return [(1, "甲", "NOUN", 10, "nsubj", "甲"), (2, "が", "ADP", 1, "case", "が"), (3, "丙", "NOUN", 4, "compound", "丙"),
            (4, item, "NOUN", 10, "obj", item), (5, "を", "ADP", 4, "case", "を"), (6, side, "NOUN", 8, "nmod", side),
            (7, "の", "ADP", 6, "case", "の"), (8, "台", "NOUN", 10, "obl", "台"), (9, "に", "ADP", 8, "case", "に"),
            (10, "置く", "VERB", 0, "ROOT", "置い"), (11, "た", "AUX", 10, "aux", "た"), (12, "。", "PUNCT", 10, "punct", "。")]


def _ask(side):
    # <side> の 台 に置いた時、丙札 は誰の担当？
    return [(1, side, "NOUN", 3, "nmod", side), (2, "の", "ADP", 1, "case", "の"), (3, "台", "NOUN", 5, "obl", "台"),
            (4, "に", "ADP", 3, "case", "に"), (5, "置く", "VERB", 7, "acl", "置い"), (6, "た", "AUX", 5, "aux", "た"),
            (7, "時", "NOUN", 13, "nmod", "時"), (8, "丙", "NOUN", 9, "compound", "丙"), (9, "札", "NOUN", 13, "nsubj", "札"),
            (10, "は", "ADP", 9, "case", "は"), (11, "誰", "PRON", 13, "nmod", "誰"), (12, "の", "ADP", 11, "case", "の"),
            (13, "担当", "NOUN", 0, "ROOT", "担当"), (14, "？", "PUNCT", 13, "punct", "？")]


S = {
    # 東 の 台 にある 品 は 甲班 が担当し、西 の 台 なら 乙班 が担当する。
    "規則": [(1, "東", "NOUN", 3, "nmod", "東"), (2, "の", "ADP", 1, "case", "の"), (3, "台", "NOUN", 5, "obl", "台"),
           (4, "に", "ADP", 3, "case", "に"), (5, "ある", "VERB", 6, "acl", "ある"), (6, "品", "NOUN", 11, "dislocated", "品"),
           (7, "は", "ADP", 6, "case", "は"), (8, "甲", "NOUN", 9, "compound", "甲"), (9, "班", "NOUN", 11, "nsubj", "班"),
           (10, "が", "ADP", 9, "case", "が"), (11, "担当", "VERB", 20, "advcl", "担当"), (12, "する", "AUX", 11, "aux", "し"),
           (13, "西", "NOUN", 15, "nmod", "西"), (14, "の", "ADP", 13, "case", "の"), (15, "台", "NOUN", 20, "advcl", "台"),
           (16, "だ", "AUX", 15, "cop", "なら"), (17, "乙", "NOUN", 18, "compound", "乙"), (18, "班", "NOUN", 20, "nsubj", "班"),
           (19, "が", "ADP", 18, "case", "が"), (20, "担当", "VERB", 0, "ROOT", "担当"), (21, "する", "AUX", 20, "aux", "する"),
           (22, "。", "PUNCT", 20, "punct", "。")],
    "東に置いた": _put("東"), "西に置いた": _put("西"), "北に置いた": _put("北"), "別の物": _put("東", "箱"),
    "問東": _ask("東"), "問西": _ask("西"), "問北": _ask("北"),
    "問どこ": [(1, "丙", "NOUN", 2, "compound", "丙"), (2, "札", "NOUN", 4, "nsubj", "札"), (3, "は", "ADP", 2, "case", "は"),
            (4, "どこ", "PRON", 0, "ROOT", "どこ"), (5, "？", "PUNCT", 4, "punct", "？")],
}
parse = lambda s: [tuple(t) for t in S[s]]
L = lambda *ks: [dict(ID=str(i + 1), 文=k) for i, k in enumerate(ks)]


def test_rule_and_event_joined_by_place_with_sources():
    d = R.decide(L("規則", "東に置いた"), "問東", parse)
    assert d["状態"] == R.HAVE and d["担い手"] == ["甲班"]
    assert d["出典"] == [dict(規則の行=dict(ID="1", 位置=11), 担い手=["甲班"], 場所="東の台")]
    assert d["出来事の行"][0]["ID"] == "2" and d["出来事の行"][0]["述語の位置"] == 10


def test_other_place_gives_other_holder():
    d = R.decide(L("規則", "西に置いた"), "問西", parse)
    assert d["担い手"] == ["乙班"] and d["出典"][0]["規則の行"]["位置"] == 20


def test_place_outside_rules_is_undetermined():
    d = R.decide(L("規則", "北に置いた"), "問北", parse)
    assert d["状態"] == R.NONE and d["担い手"] == [] and d["理由"] == "場所に合う規則なし"


def test_no_event_row_or_no_rule_is_undetermined():
    assert R.decide(L("規則", "別の物"), "問東", parse)["理由"] == "出来事の行なし"
    assert R.decide(L("規則", "西に置いた"), "問東", parse)["理由"] == "出来事の行なし"
    assert R.decide(L("東に置いた"), "問東", parse)["理由"] == "規則の行なし"
    assert R.decide(L("規則", "東に置いた"), "問どこ", parse)["理由"] == "問いに人の疑問の語が無い"
    assert R.run([dict(ID="x", 行=L("東に置いた"), 問い="問東")], parse)["集計"] == {R.NONE: 1}
