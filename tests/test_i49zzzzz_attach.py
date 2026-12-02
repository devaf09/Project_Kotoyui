"""I49zzzzz 段 9 の続き（掲示板 #168、後報 → 記録の対応）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_attach as A  # noqa: E402


def test_report_text_same_in_both_versions_and_invisible_pairs_identical():
    rows = A.world()
    by = {}
    for r in rows:
        by.setdefault(r["対"], []).append(r)
    for v in by.values():
        assert len({r["後報"] for r in v}) == 1
        if v[0]["群"] == "見えない対":
            assert len({A.visible_inputs(r) for r in v}) == 1 and {r["正しい記録"] for r in v} == set(v[0]["記録"])


def test_quote_never_attached():
    for m in A.METHODS:
        for r in A.world():
            if r["引用"]:
                assert A.attach(r, m)[0] == []


def test_counts():
    r = A.measure()
    assert r["同じ名詞"]["群ごと"]["区別できる対"]["別件に誤って付いた"] == 6
    for m in ("問いの波", "文字の二つ組", "参照"):
        assert r[m]["群ごと"]["区別できる対"]["両版で切り替わった対"] == 3
    for m in ("同じ名詞", "問いの波", "文字の二つ組"):
        assert r[m]["群ごと"]["見えない対"]["両版で切り替わった対"] == 0


def test_unique_cues_stop_without_cue_and_fall_for_set_phrase():
    r = A.measure2()
    u = r["固有の手掛かりだけ"]["群ごと"]
    assert u["明示"]["正しく付けた"] == 6
    for k in ("言い換え", "名指しなし", "両方に言及して一方を尋ねる"):
        assert u[k]["未確認"] == 6 and u[k]["別件へ付けた"] == 0
    assert u["定型句の反例"]["別件へ付けた"] == 1
    assert r["問いの波だけ"]["群ごと"]["名指しなし"]["未確認"] == 0


def test_unique_cues_use_only_records():
    rec = {"a": ("xyab", "zzab"), "b": ("cd", "cdq")}
    assert A.unique_cues(rec) == {"a": {"ab"}, "b": {"cd"}}
