"""前の行の候補の接続 v0.1（tools/kotoyui_prev_base_core.py）と比較の道具の確かめ（GiNZA の出力を写した語の並び、架空の語）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import kotoyui_prev_base_core as PB  # noqa: E402
import kotoyui_prev_base_run as R  # noqa: E402
import kotoyui_word_base_run as WR  # noqa: E402
from test_kotoyui_base_candidate import S as S2  # noqa: E402
from test_kotoyui_word_base import S as S1  # noqa: E402

S = dict(S1, **S2)
DAY1 = {"初日の行": ['丙は中にある。'], "台本の聞き返し": '何の中？', "返事": {"E": ['表の中です。'], "C": ['うん。']}, "翌日": []}


def parse(s, sents=False):
    assert not sents
    return [tuple(x) for x in S[s]]


def test_question_shapes():
    assert PB.question([], "中") == "何の中？"
    assert PB.question(["丙"], "中") == "丙の中？"
    assert PB.question(["丙", "丁"], "中") == "丙と丁のどちらの中？"
    assert PB.question(["丙", "丁", "戊"], "中") == "丙、丁、戊のどれの中？"


def test_only_experienced_group_changes_and_states_untouched(tmp_path):
    WR.run(DAY1, parse, str(tmp_path))
    spec = {"翌日": [{"名": "並列", "行": ['丙と丁を開けてください。', '丁は中にある。'], "問い": '丁はどこ？'},
                     {"名": "前の行なし", "行": ['丁は中にある。'], "問い": '丁はどこ？'},
                     {"名": "明示", "行": ['丙と丁を開けてください。', '丁は裏の中にある。'], "問い": '丁はどこ？'}]}
    res = R.run(spec, parse, str(tmp_path))
    by = {r["名"]: r["群ごと"] for r in res["翌日"]}
    assert res["状態"]["書き換えなし"]
    assert by["並列"]["E"]["なし"]["返事"] == "何の中？" and by["並列"]["E"]["あり"]["返事"] == "丁と丙のどちらの中？"
    assert by["並列"]["E"]["あり"]["種類"] == "保留"
    assert [(c["句"], c["経路"], c["助詞"]) for c in by["並列"]["E"]["あり"]["前の行の候補"]["候補"]] == [("丁", "直接", ["を"]), ("丙", "一段先", ["と"])]
    for g in ("P", "C"):
        assert by["並列"][g]["なし"]["返事"] == by["並列"][g]["あり"]["返事"] == "中"
    assert by["前の行なし"]["E"]["あり"]["返事"] == "何の中？"
    assert by["明示"]["E"]["あり"]["返事"] == by["明示"]["E"]["なし"]["返事"] == "裏の中"
    assert res["別の欄"] == dict(Eだけで変わった例=["並列"], 全群で変わった例=[], 変わらなかった例=["前の行なし", "明示"])
