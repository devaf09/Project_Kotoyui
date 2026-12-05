"""I49zzzzz P0-B の続き（掲示板 #351: 板と日誌の答えを並べる）の確かめ。文はリポジトリに無いので、自分で作った会話で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b33 as B  # noqa: E402
import i49zzzzz_writer_reference as W  # noqa: E402


def row(ID, hist, gold):
    return dict(ID=ID, 候補=["草取り", "棚拭き"], 正解対象=gold, 発話=[(a, b, []) for a, b in W.utterances(hist)])


H = "甲子：乙彦、草取りはどうなった？ ／ 丙太：棚拭きはどう？ ／ 乙彦："


def test_kinds_and_sides():
    rows = [row("Xa", H + "鎌を研いでいます。", "草取り"), row("Xb", H + "雑巾を絞っています。", "棚拭き"), row("Xc", H + "もう少しです。", "特定不能")]
    m = B.measure(rows, {"Xa": "草取り", "Xb": "棚拭き", "Xc": ""})
    per = {x["ID"]: x for x in m["行ごと"]}
    assert per["Xa"]["主の板"]["分け"] == "一致" and per["Xa"]["主の板"]["絞り"] == "宛先"
    assert per["Xb"]["主の板"]["分け"] == "対立" and per["Xb"]["主の板"]["正しかった側"] == "日誌"
    assert per["Xc"]["主の板"]["分け"] == "片方保留・板だけ答えた" and per["Xc"]["欄"] == "両方に通る版"
    assert m["読み方"]["主の板"]["最初の対立"] == "Xb"
    d = m["読み方"]["主の板"]["意味に差の有る版"]
    assert d["会話"] == 2 and d["対立で正しかった側"] == {"日誌": 1}


def test_no_open_question_is_no_clue():
    r = dict(ID="Y", 候補=["草取り", "棚拭き"], 正解対象="草取り", 発話=[("甲子", "今日は暑い。", []), ("乙彦", "そうですね。", [])])
    b = B.board_answer(r, "主の板")
    assert b["種類"] == "手掛かり無し" and b["開いた"] == 0
    assert B.kind_of(b["答え"], "") == "両方保留"
