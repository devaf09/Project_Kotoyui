"""栞・肯否の照合 v0.2 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_yesno as Y  # noqa: E402

S = {
    # 甲が 丙札 を置いた。（丙札 = 丙 + 札 の複合）
    "置いた": [(1, "甲", "NOUN", 6, "nsubj", "甲"), (2, "が", "ADP", 1, "case", "が"), (3, "丙", "NOUN", 4, "compound", "丙"),
            (4, "札", "NOUN", 6, "obj", "札"), (5, "を", "ADP", 4, "case", "を"), (6, "置く", "VERB", 0, "ROOT", "置い"),
            (7, "た", "AUX", 6, "aux", "た"), (8, "。", "PUNCT", 6, "punct", "。")],
    # 丙札は置きます。丁札は置きません。（一つの行に述語が二つ）
    "二つ": [(1, "丙", "NOUN", 2, "compound", "丙"), (2, "札", "NOUN", 4, "nsubj", "札"), (3, "は", "ADP", 2, "case", "は"),
           (4, "置く", "VERB", 0, "ROOT", "置き"), (5, "ます", "AUX", 4, "aux", "ます"), (6, "。", "PUNCT", 4, "punct", "。"),
           (7, "丁", "NOUN", 8, "compound", "丁"), (8, "札", "NOUN", 10, "nsubj", "札"), (9, "は", "ADP", 8, "case", "は"),
           (10, "置く", "VERB", 0, "ROOT", "置き"), (11, "ます", "AUX", 10, "aux", "ます"), (12, "ぬ", "AUX", 10, "aux", "ん"),
           (13, "。", "PUNCT", 10, "punct", "。")],
    # 丙札を置きますか？（提案）
    "提案": [(1, "丙", "NOUN", 2, "compound", "丙"), (2, "札", "NOUN", 4, "obj", "札"), (3, "を", "ADP", 2, "case", "を"),
           (4, "置く", "VERB", 0, "ROOT", "置き"), (5, "ます", "AUX", 4, "aux", "ます"), (6, "か", "PART", 4, "mark", "か"),
           (7, "？", "PUNCT", 4, "punct", "？")],
    # 乙が 丙札 を置かなかった。
    "乙置かず": [(1, "乙", "NOUN", 6, "nsubj", "乙"), (2, "が", "ADP", 1, "case", "が"), (3, "丙", "NOUN", 4, "compound", "丙"),
             (4, "札", "NOUN", 6, "obj", "札"), (5, "を", "ADP", 4, "case", "を"), (6, "置く", "VERB", 0, "ROOT", "置か"),
             (7, "ない", "AUX", 6, "aux", "なかっ"), (8, "た", "AUX", 6, "aux", "た"), (9, "。", "PUNCT", 6, "punct", "。")],
    "問丙": [(1, "甲", "NOUN", 5, "nsubj", "甲"), (2, "は", "ADP", 1, "case", "は"), (3, "丙", "NOUN", 4, "compound", "丙"),
           (4, "札", "NOUN", 5, "obj", "札"), (5, "置く", "VERB", 0, "ROOT", "置い"), (6, "た", "AUX", 5, "aux", "た"),
           (7, "か", "PART", 5, "mark", "か")],
    "問丙だけ": [(1, "丙", "NOUN", 2, "compound", "丙"), (2, "札", "NOUN", 3, "obj", "札"), (3, "置く", "VERB", 0, "ROOT", "置い"),
             (4, "た", "AUX", 3, "aux", "た"), (5, "か", "PART", 3, "mark", "か")],
    "問丁だけ": [(1, "丁", "NOUN", 2, "compound", "丁"), (2, "札", "NOUN", 3, "obj", "札"), (3, "置く", "VERB", 0, "ROOT", "置い"),
             (4, "た", "AUX", 3, "aux", "た"), (5, "か", "PART", 3, "mark", "か")],
}
parse = lambda s: [tuple(t) for t in S[s]]


def test_affirmed_with_source():
    d = Y.decide([dict(ID="L1", 文="置いた")], "問丙", parse)
    assert d["状態"] == "肯定" and d["出典"][0]["ID"] == "L1" and d["出典"][0]["述語の位置"] == 6 and not d["割れ"]
    assert d["出典"][0]["主語の句"] == ["甲"]


def test_two_predicates_in_one_line_are_separated():
    a = Y.decide([dict(ID="L1", 文="二つ")], "問丙だけ", parse)
    b = Y.decide([dict(ID="L1", 文="二つ")], "問丁だけ", parse)
    assert a["状態"] == "肯定" and a["出典"][0]["述語の位置"] == 4
    assert b["状態"] == "否定" and b["出典"][0]["述語の位置"] == 10 and b["出典"][0]["否定"][0]["位置"] == 12


def test_compound_head_alone_does_not_match():
    # 丁札 を問うても、丙札 の行とは結ばない（頭の 札 だけでは結ばない）。
    d = Y.decide([dict(ID="L1", 文="置いた")], "問丁だけ", parse)
    assert d["状態"] == "未確定" and d["出典"] == []


def test_proposal_is_recorded_but_not_support():
    d = Y.decide([dict(ID="L1", 文="提案")], "問丙だけ", parse)
    assert d["状態"] == "未確定" and len(d["提案"]) == 1 and d["出典"] == []


def test_split_polarity_is_undetermined_with_all_sources():
    # 丙札 を「置いた」行と「置きません」に当たる行が両方結べる時は、後の行を採らず 未確定。
    neg = [dict(ID="L1", 文="置いた"), dict(ID="L2", 文="二つ")]
    d = Y.decide(neg, "問丁だけ", parse)
    assert d["状態"] == "否定" and [h["ID"] for h in d["出典"]] == ["L2"]
    S["否丙"] = [(1, "丙", "NOUN", 2, "compound", "丙"), (2, "札", "NOUN", 4, "nsubj", "札"), (3, "は", "ADP", 2, "case", "は"),
               (4, "置く", "VERB", 0, "ROOT", "置き"), (5, "ます", "AUX", 4, "aux", "ます"), (6, "ぬ", "AUX", 4, "aux", "ん"),
               (7, "。", "PUNCT", 4, "punct", "。")]
    d = Y.decide([dict(ID="L1", 文="置いた"), dict(ID="L2", 文="否丙")], "問丙だけ", parse)
    assert d["状態"] == "未確定" and d["割れ"] and [h["ID"] for h in d["出典"]] == ["L1", "L2"]


def test_other_actor_is_neither_support_nor_denial():
    # 問いの主語は 甲。乙 が同じ品に同じ動作（の否定）をした行は、支持にも否定にも数えない。
    d = Y.decide([dict(ID="L1", 文="乙置かず")], "問丙", parse)
    assert d["状態"] == "未確定" and d["出典"] == [] and d["別の行為者"][0]["主語の句"] == ["乙"]
    d = Y.decide([dict(ID="L1", 文="乙置かず"), dict(ID="L2", 文="置いた")], "問丙", parse)
    assert d["状態"] == "肯定" and [h["ID"] for h in d["出典"]] == ["L2"] and not d["割れ"]
    r = Y.run([dict(ID="X", 行=[dict(ID="L1", 文="提案")], 問い="問丁だけ")], parse)
    assert r["集計"] == {"未確定": 1} and r["件"]["X"]["文の種類"] == "未検証"
