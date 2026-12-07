"""栞・指示の読み出し v0.1 の確かめ（手で書いた語の並び、架空）。"""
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
