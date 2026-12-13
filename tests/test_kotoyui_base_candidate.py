"""基準の候補の並べ方（tools/kotoyui_base_candidate_run.py）の確かめ（GiNZA の出力を写した語の並び、架空の語）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import kotoyui_base_candidate_run as R  # noqa: E402

S = {
    '丙と丁を開けてください。': [(1, "丙", "NOUN", 3, "nmod", "丙"), (2, "と", "ADP", 1, "case", "と"), (3, "丁", "NOUN", 5, "obj", "丁"), (4, "を", "ADP", 3, "case", "を"), (5, "開ける", "VERB", 0, "ROOT", "開け"), (6, "て", "SCONJ", 5, "mark", "て"), (7, "くださる", "AUX", 6, "fixed", "ください"), (8, "。", "PUNCT", 5, "punct", "。")],
    '丙の丁を開けてください。': [(1, "丙", "NOUN", 3, "nmod", "丙"), (2, "の", "ADP", 1, "case", "の"), (3, "丁", "NOUN", 5, "obj", "丁"), (4, "を", "ADP", 3, "case", "を"), (5, "開ける", "VERB", 0, "ROOT", "開け"), (6, "て", "SCONJ", 5, "mark", "て"), (7, "くださる", "AUX", 6, "fixed", "ください"), (8, "。", "PUNCT", 5, "punct", "。")],
    '戊は丙の中にあります。': [(1, "戊", "NOUN", 7, "nsubj", "戊"), (2, "は", "ADP", 1, "case", "は"), (3, "丙", "NOUN", 5, "nmod", "丙"), (4, "の", "ADP", 3, "case", "の"), (5, "中", "NOUN", 7, "obl", "中"), (6, "に", "ADP", 5, "case", "に"), (7, "ある", "VERB", 0, "ROOT", "あり"), (8, "ます", "AUX", 7, "aux", "ます"), (9, "。", "PUNCT", 7, "punct", "。")],
}


def parse(s, sents=False):
    assert not sents
    return [tuple(x) for x in S[s]]


def test_direct_and_one_step_keep_relation_and_particle():
    d, st = R.line_candidates(1, '丙と丁を開けてください。', parse)
    assert [(c["句"], c["係り方"], c["助詞"], c["経路"]) for c in d] == [("丁", "obj", ["を"], "直接")]
    assert [(c["句"], c["係り方"], c["助詞"], c["経路"], c["先"]) for c in st] == [("丙", "nmod", ["と"], "一段先", "丁")]
    d2, st2 = R.line_candidates(1, '丙の丁を開けてください。', parse)
    assert [(c["句"], c["助詞"]) for c in st2] == [("丙", ["の"])] and d2[0]["句"] == "丁"


def test_run_shape_and_no_answers():
    res = R.run({"対": [{"名": "甲", "行": ['丙と丁を開けてください。', '戊は丙の中にあります。']}]}, parse)
    rows = res["対"][0]["行ごと"]
    assert [r["足された数"] for r in rows] == [1, 1]
    assert [c["句"] for c in rows[1]["一段追加"]] == ["戊", "中", "丙"] and rows[1]["一段追加"][2]["先"] == "中"
    assert len(rows[0]["直接のみ"]) == 1
    try:
        R.run({"対": [{"名": "甲", "行": [], "期待": "x"}]}, parse)
        assert False
    except AssertionError:
        pass
