"""栞・観測器 v0.1（掲示板 #459）の確かめ。解析器の代わりに手で書いた語の並びを使う（架空）。"""
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_observe as O  # noqa: E402

# 「甲が乙に箱を渡した。」の形（番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形）
FAKE = {
    "甲が乙に箱を渡した。": [(1, "甲", "PROPN", 7, "nsubj", "甲"), (2, "が", "ADP", 1, "case", "が"), (3, "乙", "PROPN", 7, "obl", "乙"),
                         (4, "に", "ADP", 3, "case", "に"), (5, "箱", "NOUN", 7, "obj", "箱"), (6, "を", "ADP", 5, "case", "を"),
                         (7, "渡す", "VERB", 0, "ROOT", "渡し"), (8, "た", "AUX", 7, "aux", "た"), (9, "。", "PUNCT", 7, "punct", "。")],
    "箱を受け取ったのは誰？": [(1, "箱", "NOUN", 3, "obj", "箱"), (2, "を", "ADP", 1, "case", "を"), (3, "受け取る", "VERB", 6, "acl", "受け取っ"),
                        (4, "た", "AUX", 3, "aux", "た"), (5, "の", "SCONJ", 3, "mark", "の"), (6, "誰", "PRON", 0, "ROOT", "誰"), (7, "？", "PUNCT", 6, "punct", "？")],
}
parse = lambda s: [tuple(t) for t in FAKE[s]]


def test_observe_lists_existing_extractions_and_leaves_selection_unconnected():
    item = dict(ID="X1", 問い="箱を受け取ったのは誰？", 文=[dict(出典ID="X.1.1.1", 本文="甲が乙に箱を渡した。")])
    r = O.observe(item, parse)
    s = r["文"][0]["取り出し"]
    e = s["既存の出力"]
    assert e["物"] == ["乙", "甲", "箱"] and e["動作"] == ["渡す"]
    assert set(e["組"]) == {"甲＋渡す", "乙＋渡す", "箱＋渡す"}
    nouns = {n["見出し語"]: n for n in s["名詞"]}
    assert nouns["甲"]["付く語"] == ["が"] and nouns["乙"]["付く語"] == ["に"] and nouns["乙"]["掛かり方"] == "obl"
    assert e["名詞の間の道"]["甲→乙"] == "↑nsubj ↓obl"
    w = s["新しく保存した情報"]["語の表"]
    assert len(w) == len(FAKE["甲が乙に箱を渡した。"])  # 鍵から漏れた語も落とさない
    row = {x["原形"]: x for x in w}
    assert row["乙"]["係り先の原形"] == "渡す" and row["乙"]["依存ラベル"] == "obl" and row["乙"]["付いた助詞"] == ["に"]
    assert row["渡す"]["係り先の原形"] is None and row["た"]["係り先の位置"] == 7
    assert r["人物選択"] == {"状態": "未接続"} and r["研究者の解釈"] is None
    assert set(r["文"][0]["近さ"]) == {"問いの波", "文字の二つ組"}
    assert r["問い"]["既存の出力"]["動作"] == ["受け取る"]
    assert r["版"] == "栞・観測器 v0.2"


def test_observe_refuses_candidates_or_answers():
    with pytest.raises(AssertionError):
        O.observe(dict(ID="X", 問い="箱を受け取ったのは誰？", 文=[], 候補=["甲", "乙"]), parse)
    with pytest.raises(AssertionError):
        O.observe(dict(ID="X", 問い="箱を受け取ったのは誰？", 文=[dict(出典ID="a", 本文="甲が乙に箱を渡した。", 答え="乙")]), parse)
