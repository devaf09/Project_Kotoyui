"""栞・指示の読み出し v0.2 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_edge_probe as P  # noqa: E402
import i49zzzzz_shiori_refer as RF  # noqa: E402
import test_i49zzzzz_edge_probe as TE  # noqa: E402

S = dict(TE.S)
# 器 に 汁 が在る。
S["在る"] = [(1, "器", "NOUN", 5, "obl", "器"), (2, "に", "ADP", 1, "case", "に"), (3, "汁", "NOUN", 5, "nsubj", "汁"),
            (4, "が", "ADP", 3, "case", "が"), (5, "在る", "VERB", 0, "ROOT", "在る"), (6, "。", "PUNCT", 5, "punct", "。")]
parse = lambda s: [tuple(t) for t in S[s]]
L = TE.L


def test_single_earlier_mention_is_chosen_with_its_position():
    r = RF.resolve(L("作る1", "出す"), parse)
    assert len(r) == 1 and r[0]["行"] == "2" and r[0]["位置"] == 2 and r[0]["句"] == "汁"
    assert r[0]["状態"] == RF.FIXED and r[0]["指し先"] == dict(行="1", 位置=6) and r[0]["理由"] == "候補が 1 つ"


def test_two_mentions_hold_and_the_nearest_control_picks_the_last():
    r = RF.resolve(L("在る", "作る1", "出す"), parse)[0]
    assert r["状態"] == RF.HOLD and r["理由"] == "候補が複数" and r["候補"] == [dict(行="1", 位置=3), dict(行="2", 位置=6)]
    n = RF.resolve(L("在る", "作る1", "出す"), parse, "直前")[0]
    assert n["状態"] == RF.FIXED and n["指し先"] == dict(行="2", 位置=6)


def test_no_earlier_mention_holds_in_both_modes():
    for m in RF.MODES:
        r = RF.resolve(L("出す"), parse, m)[0]
        assert r["状態"] == RF.HOLD and r["理由"] == "候補なし"
    assert set(RF.run([dict(ID="x", 行=L("出す"))], parse)["件"]["x"]) == set(RF.MODES)


def test_edge_probe_uses_the_resolved_reference_as_an_automatic_edge():
    aid = [TE.AID[0], TE.AID[2]]  # 文をまたぐ 同じ物 の辺を外す
    it = dict(ID="x", 行=L("作る1", "出す"), 照会語="絞る", 対象=TE.N("2", 4), 補助の辺=aid)
    assert P.decide(it, parse, "A")["理由"] == "対象までの経路なし"
    d = P.decide(it, parse, "A", "絞らない")
    assert d["答え"] == "道具1" and d["数"] == dict(自動=2, 補助=2)
    assert [e["取得"] for e in d["辺"] if e["種類"] == P.SAME] == [P.AID, P.AUTO]


def _in(color):
    # <color> 器 に 汁 が在る。
    return [(1, color, "ADJ", 2, "acl", color), (2, "器", "NOUN", 6, "obl", "器"), (3, "に", "ADP", 2, "case", "に"),
            (4, "汁", "NOUN", 6, "nsubj", "汁"), (5, "が", "ADP", 4, "case", "が"), (6, "在る", "VERB", 0, "ROOT", "在る")]


def _say(color, verb="指す", part="を"):
    # <color> 器 <part> <verb> て、「その 汁 を取れ」と言った。
    return [(1, color, "ADJ", 2, "acl", color), (2, "器", "NOUN", 4, "obj", "器"), (3, part, "ADP", 2, "case", part),
            (4, verb, "VERB", 9, "advcl", verb), (5, "その", "DET", 6, "det", "その"), (6, "汁", "NOUN", 8, "obj", "汁"),
            (7, "を", "ADP", 6, "case", "を"), (8, "取る", "VERB", 9, "ccomp", "取れ"), (9, "言う", "VERB", 0, "ROOT", "言っ")]


S.update({"甲に在る": _in("甲い"), "乙に在る": _in("乙い"), "甲を指す": _say("甲い"), "乙を指す": _say("乙い"),
          "丙を指す": _say("丙い"), "甲を見る": _say("甲い", "見る")})


def test_pointing_selects_the_candidate_in_the_pointed_vessel_and_follows_the_swap():
    a = RF.resolve(L("甲に在る", "乙に在る", "甲を指す"), parse, "指差し")[0]
    b = RF.resolve(L("甲に在る", "乙に在る", "乙を指す"), parse, "指差し")[0]
    assert a["指し先"] == dict(行="1", 位置=4) and b["指し先"] == dict(行="2", 位置=4)
    assert a["理由"] == "指差しの対象に在る候補が 1 つ" and a["指差しの対象"] == [dict(行="3", 位置=2, 表示="甲い器")]
    assert [d["一致"] for d in a["候補の詳細"]] == [True, False] and a["候補の詳細"][0]["在る所"][0]["位置"] == 2


def test_mere_mention_or_unmatched_pointing_does_not_select():
    c = RF.resolve(L("甲に在る", "乙に在る", "甲を見る"), parse, "指差し")[0]
    assert c["状態"] == RF.HOLD and c["理由"] == "候補が複数" and c["指差しの対象"] == []
    d = RF.resolve(L("甲に在る", "乙に在る", "丙を指す"), parse, "指差し")[0]
    assert d["状態"] == RF.HOLD and d["理由"] == "指差しの対象に候補なし"
    e = RF.resolve(L("甲に在る", "丙を指す"), parse, "指差し")[0]
    assert e["状態"] == RF.HOLD and e["理由"] == "指差しの対象に候補なし"


def test_without_pointing_the_new_mode_keeps_the_old_rule():
    r = RF.resolve(L("作る1", "出す"), parse, "指差し")[0]
    assert r["状態"] == RF.FIXED and r["理由"] == "候補が 1 つ" and r["指し先"] == dict(行="1", 位置=6)


def test_alone_switch_counts_every_earlier_noun_and_is_off_by_default():
    S2 = dict(S)
    S2["それ在る"] = [(1, "それ", "PRON", 3, "nsubj", "それ"), (2, "は", "ADP", 1, "case", "は"),
                    (3, "在る", "VERB", 0, "ROOT", "在る")]
    p2 = lambda s: [tuple(t) for t in S2[s]]
    lines = [dict(ID="1", 文="在る"), dict(ID="2", 文="それ在る")]
    assert RF.resolve(lines, p2) == []
    RF.ALONE = True
    try:
        r = RF.resolve(lines, p2)
        assert len(r) == 1 and r[0]["種類"] == "単独" and r[0]["候補の句"] == ["器", "汁"]
        assert r[0]["状態"] == RF.HOLD and r[0]["理由"] == "候補が複数"
        assert RF.resolve(lines, p2, "直前")[0]["指し先"] == dict(行="1", 位置=3)
        one = RF.resolve([dict(ID="2", 文="それ在る")], p2)[0]
        assert one["状態"] == RF.HOLD and one["理由"] == "候補なし"
    finally:
        RF.ALONE = False
