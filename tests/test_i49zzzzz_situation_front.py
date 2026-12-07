"""問いの入口 v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_situation_front as F  # noqa: E402

A = "甲が丙札を置いた。"
B = "乙が丙札を置かなかった。"
Q = "甲は丙札を置いたか"
QW = "誰が丙札を置いたか"
P = "乙「丙札を置きますか？」"
R = "甲「はい。」"


def _row(subj, neg, stop):
    t = [(1, subj, "NOUN", 6, "nsubj", subj), (2, "が", "ADP", 1, "case", "が"), (3, "丙", "NOUN", 4, "compound", "丙"),
         (4, "札", "NOUN", 6, "obj", "札"), (5, "を", "ADP", 4, "case", "を"), (6, "置く", "VERB", 0, "ROOT", "置")]
    n = 7
    if neg:
        t.append((n, "ない", "AUX", 6, "aux", "なかっ"))
        n += 1
    t.append((n, "た", "AUX", 6, "aux", "た"))
    if stop:
        t.append((n + 1, stop, "PUNCT", 6, "punct", stop))
    return t


S = {A: _row("甲", False, "。"), B: _row("乙", True, "。"), Q: _row("甲", False, None) + [(9, "か", "PART", 6, "mark", "か")],
     QW: _row("誰", False, None) + [(9, "か", "PART", 6, "mark", "か")],
     P: [(1, "乙", "NOUN", 5, "obl", "乙"), (2, "丙", "NOUN", 3, "compound", "丙"), (3, "札", "NOUN", 5, "obj", "札"),
         (4, "を", "ADP", 3, "case", "を"), (5, "置く", "VERB", 0, "ROOT", "置き"), (6, "か", "PART", 5, "mark", "か"),
         (7, "？", "PUNCT", 5, "punct", "？")],
     R: [(1, "甲", "NOUN", 0, "ROOT", "甲"), (2, "はい", "INTJ", 1, "dep", "はい"), (3, "。", "PUNCT", 1, "punct", "。")]}
parse = lambda s: [tuple(t) for t in S[s]]


def test_hold_becomes_sourced_answer_only_when_text_supports_it():
    a = F.answer(dict(id="x", lines=[B], question=Q), parse)
    assert a["状況波"]["状態"] == "保留" and a["回答"] == "保留" and a["保留の理由"] == "別の行為者の行だけが有る"
    b = F.answer(dict(id="x", lines=[B, A], question=Q), parse)
    assert b["回答"] == "肯定" and b["回答の出所"] == "肯否の照合" and b["根拠"] == [dict(行=2, 述語の位置=6, 否定=[])]
    assert b["状況波"]["状態"] == "保留"  # 旧欄はそのまま


def test_wh_question_is_not_answered_by_yesno():
    a = F.answer(dict(id="x", lines=[A], question=QW), parse)
    assert a["疑問の語"] and a["回答"] == "保留" and a["保留の理由"].startswith("疑問の語")


def test_confirmed_wave_answer_is_not_overwritten():
    a = F.answer(dict(id="x", lines=[P, R], question=Q), parse)
    assert a["状況波"]["状態"] == "確定" and a["回答の出所"] == "状況波" and a["回答"] == a["状況波"]["答え"]
    r = F.run([dict(id="x", lines=[B], question=Q)], parse)
    assert r["回答の出所の集計"] == {"保留": 1}
