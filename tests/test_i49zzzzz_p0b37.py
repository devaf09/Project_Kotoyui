"""I49zzzzz P0-B の続き（掲示板 #373: 聞き返し直後の返事を三つの読み方で並べる）の確かめ。語の並びは手で作る。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b37 as Q  # noqa: E402

LOGS = [dict(作業="草取り", 本文="鎌で草を抜いた。"), dict(作業="棚拭き", 本文="雑巾で棚を拭いた。")]


def toks(noun, verb):
    return [(1, noun, "NOUN", 3, "obj", noun), (2, "を", "ADP", 1, "case", "を"), (3, verb, "VERB", 0, "root", verb)]


ENTRIES = [dict(作業="草取り", 語の並びたち=[toks("草", "抜く")]), dict(作業="棚拭き", 語の並びたち=[toks("棚", "拭く")])]
ROW = dict(ID="Xc", 候補=["草取り", "棚拭き"], 正解対象="特定不能",
           発話=[("甲", "草取りはどう？", []), ("甲", "棚拭きはどう？", []), ("乙", "終わりました。", [])])


def test_three_readers_side_by_side_and_grades():
    mem = Q.journal_memory(ENTRIES)
    lab, raw = Q.measure(ROW, LOGS, mem, [("草を抜くほうだよ。", toks("草", "抜く")), ("あれのほうだよ。", [])], ["草取り", "保留"])
    a1, a2 = lab["答え"]
    assert a1["日誌照合"]["答え"] == "作業1" and a1["日誌照合"]["採点"] == "戻れた"
    assert a2["日誌照合"]["答え"] == "保留" and a2["日誌照合"]["採点"] == "正しく保留"
    assert a2["参考・固有の手掛かり"]["答え"] == "保留"
    assert set(a1) >= {"波・日誌ごと", "波・重ねた記憶"}
    assert "草取り" not in str(lab) and raw["答え"][0]["人の台詞"] == "草を抜くほうだよ。"
    assert Q.grade("草取り", "保留") == "余分な断定" and Q.grade("棚拭き", "草取り") == "別の用件"


def test_raw_points_per_candidate():
    mem = Q.journal_memory(ENTRIES)
    lab, _ = Q.measure(ROW, LOGS, mem, [("草を抜くほうだよ。", toks("草", "抜く"))], ["草取り"])
    a = lab["答え"][0]
    assert a["日誌照合"]["点"] == [3, 0]
    assert len(a["波・日誌ごと"]["点"]) == 2 and abs(a["波・日誌ごと"]["点"][0] - a["波・日誌ごと"]["点"][1] - a["波・日誌ごと"]["差"]) < 2e-4


def test_raw_keeps_tokens():
    mem = Q.journal_memory(ENTRIES)
    _, raw = Q.measure(ROW, LOGS, mem, [("草を抜くほうだよ。", toks("草", "抜く"))], ["草取り"])
    assert raw["答え"][0]["分かち"] == ["草/草/NOUN", "を/を/ADP", "抜く/抜く/VERB"]
