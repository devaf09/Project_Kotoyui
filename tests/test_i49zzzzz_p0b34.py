"""I49zzzzz P0-B の続き（掲示板 #358: 文の波で日誌と返事を比べる）の確かめ。文はリポジトリに無いので、自分で作った日誌と会話で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b34 as B  # noqa: E402

LOGS = [dict(作業="草取り", 本文="鎌を研いで畑の雑草を根から抜いた。"), dict(作業="草取り", 本文="軍手をはめて畝の草を抜いた。"),
        dict(作業="棚拭き", 本文="雑巾を絞って棚の埃を拭いた。"), dict(作業="棚拭き", 本文="乾いた布で棚の板を磨いた。")]


def row(ID, reply, gold):
    return dict(ID=ID, 候補=["草取り", "棚拭き"], 正解対象=gold, 発話=[("甲", "どう？", []), ("乙", reply, [])])


def test_wave_picks_by_shared_grams_and_holds_on_exact_tie():
    tw = B.task_waves(LOGS)
    for how in B.WAVES:
        assert B.wave_answer("雑草を根から抜きました。", ["草取り", "棚拭き"], tw, how)[0] == "草取り"
        assert B.wave_answer("雑巾で棚を拭きました。", ["草取り", "棚拭き"], tw, how)[0] == "棚拭き"
    same = [dict(作業="甲", 本文="同じ文です。"), dict(作業="乙", 本文="同じ文です。")]
    assert B.wave_answer("何か。", ["甲", "乙"], B.task_waves(same), B.WAVES[0])[0] == B.HOLD


def test_measure_shape_and_grades():
    rows = [row("Xa", "雑草を根から抜きました。", "草取り"), row("Xb", "雑巾で棚を拭きました。", "棚拭き"), row("Xc", "終わりました。", "特定不能")]
    m = B.measure(rows, {"Xa": "草取り", "Xb": "", "Xc": "草取り"}, LOGS)
    per = {x["ID"]: x for x in m["行ごと"]}
    assert per["Xa"]["従来"] == "当たり" and per["Xb"]["従来"] == "保留" and per["Xc"]["従来"] == "断定"
    assert per["Xb"][B.WAVES[0]]["採点"] == "当たり"
    assert m["集計"]["意味に差の有る版"]["会話"] == 2 and m["集計"]["両方に通る版"]["会話"] == 1
