"""問いの入口 v0.9（入口の足し: 提案への返事・辿り・指示の語）と 文で答える v0.2 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_say as SAY  # noqa: E402
import i49zzzzz_situation_front as F  # noqa: E402
import test_i49zzzzz_front_v05 as V  # noqa: E402

X, S, Q = V.X, V.S, V.Q
parse = V.parse


def _offer(who, item):
    """who「item を運ぶか」"""
    return [(1, who, "NOUN", 4, "dep", who), (2, item, "NOUN", 4, "obj", item), (3, "を", "ADP", 2, "case", "を"),
            (4, "運ぶ", "VERB", 0, "ROOT", "運ぶ"), (5, "か", "PART", 4, "mark", "か"), (6, "？", "PUNCT", 4, "punct", "？")]


def _reply(who, item, verb="運ぶ", neg=False):
    """who「item は 運ぶ（ない）」。item は話題で、述語の名詞には数えない形（dep）にしてある。"""
    out = [(1, who, "NOUN", 4, "dep", who), (2, item, "NOUN", 4, "dislocated", item), (3, "は", "ADP", 2, "case", "は"),
           (4, verb, "VERB", 0, "ROOT", verb)]
    return out + ([(5, "ない", "AUX", 4, "aux", "ない")] if neg else []) + [(len(out) + (2 if neg else 1), "。", "PUNCT", 4, "punct", "。")]


QY = "丁は丙を運ぶか"
S[QY] = [(1, "丁", "NOUN", 4, "nsubj", "丁"), (2, "は", "ADP", 1, "case", "は"), (3, "丙", "NOUN", 4, "obj", "丙"),
         (4, "運ぶ", "VERB", 0, "ROOT", "運ぶ"), (5, "か", "PART", 4, "mark", "か")]
S["甲「丙を運ぶか？」"], S["乙「戊を運ぶか？」"] = _offer("甲", "丙"), _offer("乙", "戊")
S["丁「丙は運ぶ」"], S["丁「丙は運ばない」"] = _reply("丁", "丙"), _reply("丁", "丙", neg=True)
S["丁「戊は運ぶ」"], S["丁「戊は運ばない」"] = _reply("丁", "戊"), _reply("丁", "戊", neg=True)
S["丁「丙はそうする」"], S["己「丙は運ぶ」"] = _reply("丁", "丙", verb="する"), _reply("己", "丙")
S["乙「表は裏の台に」"], S["己「表は脇の台に」"] = X._put("乙", "表", "裏", "台"), X._put("己", "表", "脇", "台")
S["表の問"] = [(1, "表", "NOUN", 3, "nsubj", "表"), (2, "は", "ADP", 1, "case", "は"), (3, "どこ", "PRON", 0, "ROOT", "どこ"), (4, "？", "PUNCT", 3, "punct", "？")]
for name in ("裏", "脇", "台", "表の台", "裏の台", "脇の台"):          # 辿る時に、場所の表示とその部分を物の名として問う
    S[name + "の問"] = [(1, name, "NOUN", 3, "nsubj", name)] + S["表の問"][1:]
OFFERS = ("甲「丙を運ぶか？」", "乙「戊を運ぶか？」")


def _ask(*lines, q=QY, version=F.VERSION9):
    t = F.open_talk(version=version)
    for s in lines:
        t = F.hear(t, s, parse)
    return F.ask(t, q, parse)


class Fake:
    def build(self, lem, m, pos="VERB", quote=True, fix=True):
        return lem + "".join("＋" + x for x in m)


def test_reply_to_the_offer_about_the_asked_item_becomes_yes_or_no():
    yes, no = _ask(*OFFERS, "丁「丙は運ぶ」"), _ask(*OFFERS, "丁「丙は運ばない」")
    assert yes["回答"] == "肯定" and yes["回答の出所"] == F.J.FROM_REPLY and yes["保留の理由"] is None
    assert [g["行"] for g in yes["根拠"]] == [1, 3] and yes["根拠"][1]["否定"] == []
    assert no["回答"] == "否定" and no["根拠"][1]["否定"][0]["原形"] == "ない"
    old = _ask(*OFFERS, "丁「丙は運ばない」", version=F.VERSION7)         # v0.7 は保留のまま（出力も変えない）
    assert old["回答"] == F.S.HOLD and "提案への返事" not in old and "辿り" not in old


def test_reply_to_the_other_offer_or_without_the_verb_or_by_another_person_stays_held_with_the_reason():
    for line, why in (("丁「戊は運ぶ」", "返事の宛先が問いの件の提案でない"), ("丁「戊は運ばない」", "返事の宛先が問いの件の提案でない"),
                      ("丁「丙はそうする」", "返事に内容の述語が無い"), ("己「丙は運ぶ」", "返事の話者が問いの主語でない")):
        a = _ask(*OFFERS, line)
        assert a["回答"] == F.S.HOLD and a["保留の理由"] == "提案への返事: " + why, line
    assert _ask(*OFFERS)["回答"] == F.S.HOLD


def test_chain_follows_the_place_of_the_container_and_stops_on_a_split():
    one = _ask("甲「丙は表に」", "乙「表は裏の台に」", q=Q)
    assert one["回答"] == "表の台" and [(h["物"], h["場所"]) for h in one["辿り"]] == [("表", "裏の台")] and one["辿り"][0]["根拠の行"] == [2]
    split = _ask("甲「丙は表に」", "乙「表は裏の台に」", "己「表は脇の台に」", q=Q)
    assert split["回答"] == "表の台" and split["辿り"][0]["場所"] is None and split["辿り"][0]["状態"] == F.SW.T.SPLIT
    assert [c["場所"] for c in split["辿り"][0]["候補"]] == ["裏の台", "脇の台"]
    assert _ask("甲「丙は表に」", q=Q)["辿り"] == []                       # 器の報告が無ければ辿らない
    assert _ask("甲「丙は表に」", "乙「丙は裏に」", q=Q)["辿り"] == []      # 保留の時は辿らない


def test_say2_makes_sentences_for_a_split_hold_a_yes_no_answer_and_each_hop():
    fake = Fake()
    hold = SAY.say2(_ask("甲「丙は表に」", "乙「丙は裏に」", q=Q), Q, fake)
    assert hold["文"] == "丙は、表の台という報告と裏の台という報告がある。" and hold["組まない理由"] is None
    assert SAY.say2(_ask(*OFFERS, "丁「丙は運ばない」"), "丁は丙を運びますか", fake)["文"] == "いいえ、運ぶ＋丁寧＋否定。"
    assert SAY.say2(_ask(*OFFERS, "丁「丙は運ぶ」"), QY, fake)["文"] == "はい、運ぶ。"
    hop = SAY.say2(_ask("甲「丙は表に」", "乙「表は裏の台に」", "己「表は脇の台に」", q=Q), Q, fake)
    assert hop["文"] == "丙は表の台にある。表は、裏の台という報告と脇の台という報告がある。" and hop["辿りの文"] == 1
    assert SAY.say2(_ask(*OFFERS), QY, fake)["文"] is None and SAY.say2(_ask("甲「丙は表に」", q=Q), Q, None)["文"] is None


def test_talk_versions_can_answer_one_shot_items_the_same_as_hearing_the_lines_then_asking():
    item = dict(id="x", lines=[*OFFERS, "丁「丙は運ばない」"], question=QY)
    one = F.run([item], parse, version=F.VERSION9)
    assert one["版"] == F.VERSION9 and one["出力"]["x"] == _ask(*item["lines"]) and one["回答の出所の集計"] == {F.J.FROM_REPLY: 1}
    assert F.run([item], parse, version=F.VERSION7)["出力"]["x"]["回答"] == F.S.HOLD
    place = dict(id="y", lines=["甲「丙は表に」", "乙「丙は裏に」"], question=Q)
    assert F.run([place], parse, version=F.VERSION7)["出力"]["y"]["回答"] == F.answer5(place, parse)["回答"] == F.S.HOLD
