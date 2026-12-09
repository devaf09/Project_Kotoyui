"""読み聞かせの観測 v0.1 の確かめ（手で書いた語の並び、架空）。続きの行そのものを答えにして、予想と比べる。"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_read_aloud_run as R  # noqa: E402
import i49zzzzz_small_loop as L  # noqa: E402
import test_i49zzzzz_small_loop as T  # noqa: E402

R.ASK = "%sの問"                                                   # 確かめの語の表に在る問いの形
ONE = ["甲「丙は表に」", "乙「丙は裏に」", "丁「丙は表に」", "甲「戊は表に」", "乙「戊は裏に」", "丁「戊は表に」"]


def _res(rows):
    return [(r["行"], r["物"], r["実際"], r["結果"], r["予想の種類"]) for r in rows]


def test_the_next_line_is_the_answer_and_the_guess_before_it_is_scored():
    mind, rows, kinds = R.read_day(L, L.new(), ONE, T.parse)
    assert _res(rows) == [(1, "丙", "表の台", R.FIRST, None), (2, "丙", "裏の台", R.MISS, L.ANSWER), (3, "丙", "表の台", R.NONE, L.HOLD),
                          (4, "戊", "表の台", R.FIRST, None), (5, "戊", "裏の台", R.MISS, L.ANSWER), (6, "戊", "表の台", R.HIT, L.LEAN)]
    assert kinds == {R.LINE_IN: 6}
    assert [(e["出どころ"], e["結果"]) for e in mind["経験"]["経験"]] == [("甲", "支持"), ("乙", "反証"), ("甲", "支持"), ("乙", "反証")]
    assert rows[5]["経験の出典"] == 1 and rows[4]["後の判断"] == L.LEAN      # 丙の決着で残った経験が、戊の割れで仮の答えに成り、続きの行で当たる


def test_counts_carry_no_words_and_experience_crosses_days_and_works():
    out = R.observe({"作品": {"一": ONE[:3], "二": ONE[3:]}}, L, T.parse, day=3)
    assert out["一"]["数"]["結果"] == {R.FIRST: 1, R.HIT: 0, R.MISS: 1, R.NONE: 1, R.UNREAD: 0}
    assert out["二"]["数"]["結果"] == {R.FIRST: 1, R.HIT: 1, R.MISS: 1, R.NONE: 0, R.UNREAD: 0}      # 経験は作品をまたいで持ち越す
    assert out["二"]["数"]["予想の種類ごと"] == {L.LEAN + " / " + R.HIT: 1, L.ANSWER + " / " + R.MISS: 1}
    assert out["二"]["経験の数"] == dict(支持=2, 反証=2, 出どころ=2, 未確認=0) and out["一"]["日"] == 1
    text = json.dumps({k: dict(v, 比べ=None) for k, v in out.items()}, ensure_ascii=False)
    assert not any(w in text for w in ("甲", "乙", "丙", "丁", "戊", "表", "裏"))


def test_a_repeat_by_the_same_source_or_a_line_without_a_pair_is_not_compared():
    mind, rows, kinds = R.read_day(L, L.new(), ["甲「丙は表に」", "甲「丙は表に」", "丁「見た」"], T.parse)
    assert _res(rows) == [(1, "丙", "表の台", R.FIRST, None)]
    assert kinds == {R.LINE_IN: 1, R.LINE_SKIP: 1, R.LINE_TIME: 1}


def test_v02_scores_a_repeat_by_the_same_source_as_a_reobservation_without_adding_a_vote():
    lines = ["甲「丙は表に」", "甲「丙は表に」", "乙「丙は裏に」", "甲「丙は表に」"]
    mind1, rows1, _ = R.read_day(L, L.new(), lines, T.parse)
    mind2, rows2, kinds = R.read_day(L, L.new(), lines, T.parse, again=True)
    assert _res(rows1) == [(1, "丙", "表の台", R.FIRST, None), (3, "丙", "裏の台", R.MISS, L.ANSWER)]            # v0.1 は前のまま
    assert [(r["行"], r["結果"], r["再観測"]) for r in rows2] == [(1, R.FIRST, False), (2, R.HIT, True), (3, R.MISS, False), (4, R.NONE, True)]
    assert mind1 == mind2 and kinds == {R.LINE_IN: 2, R.LINE_SKIP: 2}                                  # 票も経験も増えない
    assert R.count(rows2)["うち再観測"] == {R.HIT: 1, R.NONE: 1} and "うち再観測" not in R.count(rows1)
