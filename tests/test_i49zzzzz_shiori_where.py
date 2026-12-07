"""栞・物の場所の読み出し v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_where as W  # noqa: E402

S = {
    # 甲は 丙札 を 東 の 台 に置いた。
    "置いた": [(1, "甲", "NOUN", 10, "nsubj", "甲"), (2, "は", "ADP", 1, "case", "は"), (3, "丙", "NOUN", 4, "compound", "丙"),
            (4, "札", "NOUN", 10, "obj", "札"), (5, "を", "ADP", 4, "case", "を"), (6, "東", "NOUN", 8, "nmod", "東"),
            (7, "の", "ADP", 6, "case", "の"), (8, "台", "NOUN", 10, "obl", "台"), (9, "に", "ADP", 8, "case", "に"),
            (10, "置く", "VERB", 0, "ROOT", "置い"), (11, "た", "AUX", 10, "aux", "た"), (12, "。", "PUNCT", 10, "punct", "。")],
    # 乙が 丙札 を取り、奥へ運んだ。（後ろの述語に目的語が無い）
    "取り運ぶ": [(1, "乙", "NOUN", 6, "nsubj", "乙"), (2, "が", "ADP", 1, "case", "が"), (3, "丙", "NOUN", 4, "compound", "丙"),
             (4, "札", "NOUN", 6, "obj", "札"), (5, "を", "ADP", 4, "case", "を"), (6, "取る", "VERB", 10, "advcl", "取り"),
             (7, "、", "PUNCT", 6, "punct", "、"), (8, "奥", "NOUN", 10, "obl", "奥"), (9, "へ", "ADP", 8, "case", "へ"),
             (10, "運ぶ", "VERB", 0, "ROOT", "運ん"), (11, "た", "AUX", 10, "aux", "だ"), (12, "。", "PUNCT", 10, "punct", "。")],
    # その後、甲だけが奥へ行った。（物が付かない）
    "人だけ": [(1, "後", "NOUN", 6, "obl", "後"), (2, "甲", "NOUN", 6, "nsubj", "甲"), (3, "が", "ADP", 2, "case", "が"),
            (4, "奥", "NOUN", 6, "obl", "奥"), (5, "へ", "ADP", 4, "case", "へ"), (6, "行く", "VERB", 0, "ROOT", "行っ"),
            (7, "た", "AUX", 6, "aux", "た"), (8, "。", "PUNCT", 6, "punct", "。")],
    # 丙札 はいまどこ？
    "問": [(1, "丙", "NOUN", 2, "compound", "丙"), (2, "札", "NOUN", 5, "nsubj", "札"), (3, "は", "ADP", 2, "case", "は"),
          (4, "いま", "ADV", 5, "advmod", "いま"), (5, "どこ", "PRON", 0, "ROOT", "どこ"), (6, "？", "PUNCT", 5, "punct", "？")],
}
parse = lambda s: [tuple(t) for t in S[s]]
L = lambda *ks: [dict(ID=str(i + 1), 文=k) for i, k in enumerate(ks)]


def test_place_where_item_was_put_with_source():
    d = W.decide(L("置いた"), "問", parse)
    assert d["問いの物"] == ["丙札"] and d["状態"] == "場所あり" and d["場所"] == ["東の台"]
    assert d["出典"][0]["ID"] == "1" and d["出典"][0]["述語の位置"] == 10 and d["出典"][0]["場所"][0]["位置"] == 8


def test_later_move_updates_place_through_shared_object():
    d = W.decide(L("置いた", "取り運ぶ"), "問", parse)
    assert d["場所"] == ["奥"] and d["出典"][0]["ID"] == "2" and d["出典"][0]["物"][0]["共有"] is True
    assert [h["ID"] for h in d["履歴"]] == ["1", "2"]


def test_person_only_move_does_not_move_the_item():
    d = W.decide(L("置いた", "人だけ"), "問", parse)
    assert d["場所"] == ["東の台"] and d["出典"][0]["ID"] == "1"
    assert [(r["ID"], r["場所"][0]["句"]) for r in d["物が付かない行"]] == [("2", "奥")]


def test_no_place_row_is_undetermined():
    d = W.decide(L("人だけ"), "問", parse)
    assert d["状態"] == "未確定" and d["場所"] == [] and d["出典"] == []
    assert W.run([dict(ID="x", 行=L("人だけ"), 問い="問")], parse)["集計"] == {"未確定": 1}
