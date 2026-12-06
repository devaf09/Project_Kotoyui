"""栞・述語の読み出し v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_event as E  # noqa: E402
import i49zzzzz_shiori_roles as R  # noqa: E402

S = {
    "甲が乙に札を置かなかった。": [(1, "甲", "NOUN", 7, "nsubj", "甲"), (2, "が", "ADP", 1, "case", "が"), (3, "乙", "NOUN", 7, "obl", "乙"),
                              (4, "に", "ADP", 3, "case", "に"), (5, "札", "NOUN", 7, "obj", "札"), (6, "を", "ADP", 5, "case", "を"),
                              (7, "置く", "VERB", 0, "ROOT", "置か"), (8, "ない", "AUX", 7, "aux", "なかっ"), (9, "た", "AUX", 7, "aux", "た"),
                              (10, "。", "PUNCT", 7, "punct", "。")],
    "甲は乙に札を置いたか": [(1, "甲", "NOUN", 6, "nsubj", "甲"), (2, "は", "ADP", 1, "case", "は"), (3, "乙", "NOUN", 6, "obl", "乙"),
                         (4, "に", "ADP", 3, "case", "に"), (5, "札", "NOUN", 6, "obj", "札"), (6, "置く", "VERB", 0, "ROOT", "置い"),
                         (7, "た", "AUX", 6, "aux", "た"), (8, "か", "PART", 6, "mark", "か")],
}
parse = lambda s: [tuple(t) for t in S[s]]


def test_rows_keep_positions_and_aux_without_judging():
    r = E.read_item(dict(ID="X", 文="甲が乙に札を置かなかった。"), "甲は乙に札を置いたか", R.new_state(), parse)
    v = r["述語"][0]
    assert v["原形"] == "置く" and v["係り先"]["ラベル"] == "ROOT"
    assert [(n["位置"], n["原形"], n["ラベル"], n["助詞"]) for n in v["名詞"]] == [(1, "甲", "nsubj", ["が"]), (3, "乙", "obl", ["に"]), (5, "札", "obj", ["を"])]
    assert [(x["位置"], x["原形"]) for x in v["助動詞"]] == [(8, "ない"), (9, "た")]
    assert r["判定"] == "しない" and r["役割の支持"]["渡せた鍵"] is None
    assert [x["原形"] for x in r["問いの述語"][0]["その他"]] == ["か"]
