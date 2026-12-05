"""I49zzzzz P0-B の続き（掲示板 #393: 誤選択を既存の振り返りに渡す）の確かめ。語の並びは手で作る。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b40 as Q  # noqa: E402
import i49zzzzz_demo_log as D  # noqa: E402


def toks(noun, verb):
    return [(1, noun, "NOUN", 3, "obj", noun), (2, "を", "ADP", 1, "case", "を"), (3, verb, "VERB", 0, "root", verb)]


LOGS = [dict(作業="草取り", 本文="草取りで草を抜いた。"), dict(作業="棚拭き", 本文="棚拭きで棚を拭いた。")]
MEM = D.memory([dict(作業="草取り", 語の並びたち=[toks("草", "抜く")]), dict(作業="棚拭き", 語の並びたち=[toks("棚", "拭く")])])
ROW = dict(ID="X", 候補=["草取り", "棚拭き"], 発話=[("甲", "草取りはどう？", []), ("甲", "棚拭きはどう？", []), ("乙", "あれの方。", [])])
ANS = ("あれの方。", [])


def test_three_later_kinds_and_speaker_rule():
    a = Q.case(ROW, LOGS, MEM, ANS, ("棚拭き", -0.01), Q.LATER[0])
    assert not a["対象に選ばれた"] and a["後の用件"] == "棚拭き"
    b = Q.case(ROW, LOGS, MEM, ANS, ("棚拭き", -0.01), Q.LATER[1])
    assert b["対象に選ばれた"] and b["足した発話"] == 0 and b["後の用件"] == "棚拭き"
    c_same = Q.case(ROW, LOGS, MEM, ANS, ("棚拭き", -0.01), Q.LATER[2], ("草を抜く方。", toks("草", "抜く")), "乙")
    assert c_same["足した発話"] == 0 and not c_same["解釈が変わった"]          # 同じ話者は新しい根拠にしない（130 節の規則）
    c_other = Q.case(ROW, LOGS, MEM, ANS, ("棚拭き", -0.01), Q.LATER[2], ("草を抜く方。", toks("草", "抜く")), "丙")
    assert c_other["足した発話"] == 1 and c_other["後の用件"] == "草取り" and c_other["後の点差_日誌"] == 3
    y = Q.label(c_other, ROW["候補"], "草取り")
    assert y["誤りを直した"] and not y["正答の誤修正"] and y["後の用件"] == "作業1"
