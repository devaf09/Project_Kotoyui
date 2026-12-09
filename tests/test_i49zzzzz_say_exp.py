"""文で答える v0.1 と 出どころの経験 v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_say as SAY  # noqa: E402
import i49zzzzz_situation_front as F  # noqa: E402
import i49zzzzz_source_exp as E  # noqa: E402
import i49zzzzz_talk_script_run as R  # noqa: E402
import test_i49zzzzz_front_v05 as V  # noqa: E402

X, S, Q = V.X, V.S, V.Q
Q2 = "戊の問"
S[Q2] = [(1, "戊", "NOUN", 3, "nsubj", "戊"), (2, "は", "ADP", 1, "case", "は"), (3, "どこ", "PRON", 0, "ROOT", "どこ"), (4, "？", "PUNCT", 3, "punct", "？")]
for who, side in (("甲", "表"), ("甲", "裏"), ("乙", "表"), ("乙", "裏"), ("丁", "表"), ("己", "裏")):
    S["%s「戊は%sに」" % (who, side)] = X._put(who, "戊", side, "台")
parse = V.parse
HEAD = [{"行": "甲「丙は表に」"}, {"行": "乙「丙は裏に」"}, {"問い": Q}]
MORE = [{"行": "丁「丙は表に」"}, {"問い": Q}]


class Fake:
    """形の部品の代わり。頼まれた動詞と印を覚えて、決まった形を返す。"""

    def __init__(self):
        self.asked = []

    def build(self, lem, m, pos="VERB", quote=True, fix=True):
        self.asked.append((lem, tuple(m), fix))
        return "あり〼" if m else "ある"


def _rows(*steps, former=None):
    return R.observe({"場面": {"x": list(steps)}}, F, E, SAY, parse, F.VERSION7, former)["x"]


def test_later_independent_report_turns_the_held_sources_into_experience_and_the_next_hold_shows_a_lean():
    rec = _rows(*HEAD, *MORE, {"行": "甲「戊は表に」"}, {"行": "乙「戊は裏に」"}, {"問い": Q2})
    a, b, c = rec["問いごと"]
    assert a["回答"] == F.S.HOLD and a["経験"] == [] and a["未確認"] == ["丙"] and a["経験の読み"]["理由"] == "経験なし"
    assert b["回答"] == "表の台" and b["経験"] == [dict(出どころ="甲", 結果="支持", 物="丙"), dict(出どころ="乙", 結果="反証", 物="丙")] and b["未確認"] == []
    assert c["回答"] == F.S.HOLD and c["保留の理由"] == F.SPLIT_WHY                        # 回答は保留のまま
    assert c["経験の読み"]["経験からの候補"] == "表の台" and c["経験の読み"]["理由"] is None
    src = rec["経験の出典"][0]["出典"]
    assert src["物"] == "丙" and src["言った場所"] == "表の台" and [g["行"] for g in src["決着の根拠"]] == [1, 3]
    swapped = _rows(*HEAD, *MORE, {"行": "甲「戊は裏に」"}, {"行": "乙「戊は表に」"}, {"問い": Q2})["問いごと"][2]
    assert swapped["回答"] == F.S.HOLD and swapped["経験の読み"]["経験からの候補"] == "裏の台"   # 場所でなく、言った人に付く


def test_no_lean_without_a_settled_hold_or_for_other_speakers():
    none = _rows(*HEAD, {"行": "甲「戊は表に」"}, {"行": "乙「戊は裏に」"}, {"問い": Q2})["問いごと"][1]
    assert none["経験"] == [] and none["経験の読み"]["経験からの候補"] is None and none["経験の読み"]["理由"] == "経験なし"
    quote = _rows(*HEAD, {"行": "丁「甲の話を読む」"}, *MORE, {"行": "甲「戊は表に」"}, {"行": "乙「戊は裏に」"}, {"問い": Q2})["問いごと"]
    assert quote[1]["回答"] == F.S.HOLD and quote[2]["経験"] == [] and quote[2]["経験の読み"]["経験からの候補"] is None   # 読み上げでは決着しない
    other = _rows(*HEAD, *MORE, {"行": "丁「戊は表に」"}, {"行": "己「戊は裏に」"}, {"問い": Q2})["問いごと"][2]
    assert other["経験の読み"]["経験からの候補"] is None and other["経験の読み"]["理由"] == "経験なし"
    unasked = _rows({"行": "甲「丙は表に」"}, {"行": "乙「丙は裏に」"}, *MORE, {"行": "甲「戊は表に」"}, {"行": "乙「戊は裏に」"}, {"問い": Q2})["問いごと"][1]
    assert unasked["経験"] == [] and unasked["経験の読み"]["理由"] == "経験なし"            # 保留を見ていなければ経験に成らない


def test_experience_can_be_undone_by_its_source_and_conflict_gives_no_lean():
    t = F.open_talk(version=F.VERSION7)
    exp = E.new()
    for st in HEAD + MORE:
        if "行" in st:
            t = F.hear(t, st["行"], parse)
        else:
            a = F.ask(t, st["問い"], parse)
            exp = E.note(E.settle(exp, a), a)
    assert E.count(exp, "甲") == dict(支持=1, 反証=0) and E.count(exp, "乙") == dict(支持=0, 反証=1)
    assert E.undo(exp, "丙") == dict(未確認=[], 経験=[])
    both = dict(exp, 経験=exp["経験"] + [dict(出どころ="乙", 結果="支持", 出典=dict(物="仮")), dict(出どころ="乙", 結果="支持", 出典=dict(物="仮"))])
    for s in ("甲「戊は表に」", "乙「戊は裏に」"):
        t = F.hear(t, s, parse)
    ln = E.lean(both, F.ask(t, Q2, parse))
    assert ln["経験からの候補"] is None and ln["理由"] == "競合"


def test_say_builds_one_sentence_for_a_place_answer_and_matches_the_politeness_of_the_question():
    fake = Fake()
    rows = _rows(*HEAD, *MORE, former=fake)["問いごと"]
    assert rows[0]["文で答える"]["文"] is None and "未接続" in rows[0]["文で答える"]["組まない理由"]   # 保留は組まない
    assert rows[1]["文で答える"]["文"] == "丙は表の台にある。" and rows[1]["文で答える"]["丁寧"] is False
    assert fake.asked == [("ある", (), ("混ぜる", 3.0, False))]
    a = F.ask(F.hear(F.hear(F.hear(F.open_talk(), "甲「丙は表に」", parse), "乙「丙は裏に」", parse), "丁「丙は表に」", parse), Q, parse)
    polite = SAY.say(a, "丙はどこにありますか？", fake)
    assert polite["文"] == "丙は表の台にあり〼。" and polite["丁寧"] is True and polite["問いの終わり"] == "にありますか"
    assert a["回答"] == "表の台"                                                        # 回答の中身は変えない
    assert SAY.say(a, Q, None)["組まない理由"] == "未接続（形の材料が無い）"
