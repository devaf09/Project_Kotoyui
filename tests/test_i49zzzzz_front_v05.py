"""問いの入口 v0.5 の確かめ（手で書いた語の並び、架空）。場所の問いを、出どころで数える思考の波の読みで答える。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_situation_front as F  # noqa: E402
import test_i49zzzzz_source_wave as X  # noqa: E402

S = dict(X.S)
S["丙は表に"] = X._put("丙", "丙", "表", "台")[1:]                       # 話者の無い行（語り手）
S["丙は裏に"] = X._put("丙", "丙", "裏", "台")[1:]
S["甲「丙は裏に」"] = X._put("甲", "丙", "裏", "台")
S["丁「丙は表にない」"] = X._put("丁", "丙", "表", "台")[:8] + [(9, "ない", "AUX", 8, "aux", "ない"), (10, "。", "PUNCT", 8, "punct", "。")]
for k in ("丙は表に", "丙は裏に"):
    S[k] = [(i, w, u, h - 1 if h else 0, d, f) for i, (_, w, u, h, d, f) in enumerate(S[k], 1)]
parse = lambda s: [tuple(t) for t in S[s]]
Q = X.Q


def _both(*lines):
    it = dict(id="x", lines=list(lines), question=Q)
    return F.answer4(it, parse), F.answer5(it, parse)


def test_split_reports_are_held_with_both_candidates_instead_of_the_last_line():
    a4, a5 = _both("甲「丙は表に」", "乙「丙は裏に」")
    assert a4["回答"] == "裏の台" and a4["回答の出所"] == F.FROM_WHERE                                # v0.4 は最後の行を言い切る
    assert a5["回答"] == F.S.HOLD and a5["保留の理由"] == F.SPLIT_WHY and a5["回答の出所"] is None
    assert [c["場所"] for c in a5["思考の波"]["候補"]] == ["表の台", "裏の台"] and a5["返事の宛先"] == a4["返事の宛先"]


def test_own_observation_gives_an_answer_and_quotation_does_not():
    _, a5 = _both("甲「丙は表に」", "乙「丙は裏に」", "丁「見た」", "丁「丙は表に」")
    assert a5["回答"] == "表の台" and a5["回答の出所"] == F.FROM_THINK
    assert a5["根拠"] == [dict(行=1, 出どころ="甲", 説明の行=None), dict(行=4, 出どころ="丁", 説明の行="3")]
    a4, q5 = _both("甲「丙は表に」", "乙「丙は裏に」", "丁「甲の話を読む」", "丁「丙は表に」")
    assert a4["回答"] == "表の台" and q5["回答"] == F.S.HOLD and q5["保留の理由"] == F.SPLIT_WHY
    assert q5["思考の波"]["説明の読み"]["丁"]["読み"]["出どころ"] == ["甲"]


def test_same_source_saying_a_new_place_is_an_update_not_a_split():
    for lines in (("甲「丙は表に」", "甲「丙は裏に」"), ("丙は表に", "丙は裏に")):
        a4, a5 = _both(*lines)
        assert a5["回答"] == "裏の台" == a4["回答"] and a5["回答の出所"] == F.FROM_THINK and [r["行"] for r in a5["根拠"]] == [2]
        front, back = a5["思考の波"]["候補"]
        assert abs(front["支持"]) < 0.05 and abs(back["支持"] - 1) < 0.05 and front["出典"][0]["行"][0]["取り下げ"] == "2"   # 前の報告は消さず、印だけ
        assert a5["思考の波"]["支持の比"] is None or a5["思考の波"]["支持の比"] > 0                          # 分母が 0 以下の比は未定義


def test_single_candidate_and_non_place_questions_stay_as_in_v04():
    a4, a5 = _both("甲「丙は表に」")
    assert a5["回答"] == a4["回答"] == "表の台" and a5["根拠"] == [dict(行=1, 出どころ="甲", 説明の行=None)]
    a4, a5 = _both("丁「見た」")
    assert a5["思考の波"] is None and {k: v for k, v in a5.items() if k != "思考の波"} == a4                 # 場所の行が無ければ v0.4 と同じ保留


def test_negated_line_is_not_a_vote():
    _, a5 = _both("甲「丙は表に」", "乙「丙は裏に」", "丁「丙は表にない」")
    assert a5["回答"] == F.S.HOLD and abs(a5["思考の波"]["候補"][0]["支持"] - 1) < 0.05


def test_versions_are_registered_and_defaults_do_not_change():
    items = [dict(id="x", lines=["甲「丙は表に」", "乙「丙は裏に」"], question=Q)]
    assert F.run(items, parse)["版"] == "問いの入口 v0.3" and F.run(items, parse, version=F.VERSION5)["回答の出所の集計"] == {"保留": 1}
    assert F.run(items, parse, version=F.VERSION4)["回答の出所の集計"] == {F.FROM_WHERE: 1}
