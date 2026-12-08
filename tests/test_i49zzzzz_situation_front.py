"""問いの入口 v0.3 の確かめ（手で書いた語の並び、架空）。"""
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


def test_where_question_gets_sourced_place_only_when_item_is_in_the_row():
    T = "甲は丙札を東の台に置いた。"
    M = "その後、甲だけが奥へ行った。"
    QD = "丙札はいまどこ？"
    S[T] = [(1, "甲", "NOUN", 10, "nsubj", "甲"), (2, "は", "ADP", 1, "case", "は"), (3, "丙", "NOUN", 4, "compound", "丙"),
            (4, "札", "NOUN", 10, "obj", "札"), (5, "を", "ADP", 4, "case", "を"), (6, "東", "NOUN", 8, "nmod", "東"),
            (7, "の", "ADP", 6, "case", "の"), (8, "台", "NOUN", 10, "obl", "台"), (9, "に", "ADP", 8, "case", "に"),
            (10, "置く", "VERB", 0, "ROOT", "置い"), (11, "た", "AUX", 10, "aux", "た"), (12, "。", "PUNCT", 10, "punct", "。")]
    S[M] = [(1, "後", "NOUN", 6, "obl", "後"), (2, "甲", "NOUN", 6, "nsubj", "甲"), (3, "が", "ADP", 2, "case", "が"),
            (4, "奥", "NOUN", 6, "obl", "奥"), (5, "へ", "ADP", 4, "case", "へ"), (6, "行く", "VERB", 0, "ROOT", "行っ"),
            (7, "た", "AUX", 6, "aux", "た"), (8, "。", "PUNCT", 6, "punct", "。")]
    S[QD] = [(1, "丙", "NOUN", 2, "compound", "丙"), (2, "札", "NOUN", 5, "nsubj", "札"), (3, "は", "ADP", 2, "case", "は"),
             (4, "いま", "ADV", 5, "advmod", "いま"), (5, "どこ", "PRON", 0, "ROOT", "どこ"), (6, "？", "PUNCT", 5, "punct", "？")]
    a = F.answer(dict(id="x", lines=[T, M], question=QD), parse)
    assert a["回答"] == "東の台" and a["回答の出所"] == "物の場所の読み出し"
    assert a["根拠"] == [dict(行=1, 述語の位置=10, 場所の位置=[8], 共有=False)]
    b = F.answer(dict(id="x", lines=[M], question=QD), parse)
    assert b["回答"] == "保留" and b["保留の理由"] == "場所の行なし"


def test_who_question_gets_holder_from_rule_and_event():
    import test_i49zzzzz_shiori_role as TR
    a = F.answer(dict(id="x", lines=["規則", "東に置いた"], question="問東"), TR.parse)
    assert a["状況波"]["状態"] == "保留" and a["回答"] == "甲班" and a["回答の出所"] == "担い手の読み出し"
    assert a["根拠"] == [dict(規則の行=1, 規則の位置=11, 場所="東の台"), dict(出来事の行=2, 述語の位置=10)]
    b = F.answer(dict(id="x", lines=["規則", "北に置いた"], question="問北"), TR.parse)
    assert b["回答"] == "保留" and b["保留の理由"] == "担い手: 場所に合う規則なし"


def test_v04_shows_wave_result_as_destination_and_never_as_answer():
    it = dict(id="x", lines=[P, R], question=Q)
    old, new = F.answer(it, parse), F.answer4(it, parse)
    assert old["回答の出所"] == "状況波" and "返事の宛先" not in old
    d = new["返事の宛先"]
    assert d == dict(状態="確定", 行=old["状況波"]["宛先"], 問いの件=old["状況波"]["問いの件"], 発話=old["状況波"]["答え"], 根拠の行=old["状況波"]["根拠の行"])
    assert new["回答の出所"] != "状況波" and new["回答"] != old["状況波"]["答え"] and new["状況波"] == old["状況波"]
    assert new["回答"] == "保留" and new["保留の理由"] == "結べる行なし"       # 宛先が決まっても、中身を読めなければ保留


def test_v04_keeps_sourced_answers_and_v03_stays_default():
    for lines, q in (([B], Q), ([B, A], Q), ([A], QW)):
        it = dict(id="x", lines=lines, question=q)
        old, new = F.answer(it, parse), F.answer4(it, parse)
        assert new["返事の宛先"]["状態"] == "保留" and new["返事の宛先"]["発話"] is None
        assert {k: v for k, v in new.items() if k != "返事の宛先"} == old       # 旧欄が保留の問いは、宛先の欄が増えるだけ
    items = [dict(id="x", lines=[P, R], question=Q)]
    assert F.run(items, parse) == F.run(items, parse, version=F.VERSION) and F.run(items, parse)["版"] == "問いの入口 v0.3"
    r4 = F.run(items, parse, version=F.VERSION4)
    assert r4["版"] == "問いの入口 v0.4" and r4["回答の出所の集計"] == {"保留": 1} and F.run(items, parse)["回答の出所の集計"] == {"状況波": 1}
