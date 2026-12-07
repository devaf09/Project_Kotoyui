"""辺の窓口 v0.1（補助付き診断）の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_edge_probe as P  # noqa: E402


def _made(tool, thing, verb="置く"):
    # 甲は <tool> で 絞る した <thing> を <verb>。
    return [(1, "甲", "NOUN", 8, "nsubj", "甲"), (2, "は", "ADP", 1, "case", "は"), (3, tool, "NOUN", 5, "obl", tool),
            (4, "で", "ADP", 3, "case", "で"), (5, "絞る", "VERB", 6, "acl", "絞っ"), (6, thing, "NOUN", 8, "obj", thing),
            (7, "を", "ADP", 6, "case", "を"), (8, verb, "VERB", 0, "ROOT", verb), (9, "。", "PUNCT", 8, "punct", "。")]


S = {
    "作る1": _made("道具1", "汁"), "作る2": _made("道具2", "汁"), "場所": _made("道具1", "部屋", "掃く"),
    # その 汁 を 品 として出した。
    "出す": [(1, "その", "DET", 2, "det", "その"), (2, "汁", "NOUN", 5, "obj", "汁"), (3, "を", "ADP", 2, "case", "を"),
           (4, "品", "NOUN", 5, "obl", "品"), (5, "出す", "VERB", 0, "ROOT", "出し"), (6, "。", "PUNCT", 5, "punct", "。")],
    # 道具1 は 器 を温めた。
    "別件": [(1, "道具1", "NOUN", 5, "nsubj", "道具1"), (2, "は", "ADP", 1, "case", "は"), (3, "器", "NOUN", 5, "obj", "器"),
           (4, "を", "ADP", 3, "case", "を"), (5, "温める", "VERB", 0, "ROOT", "温め"), (6, "。", "PUNCT", 5, "punct", "。")],
}
parse = lambda s: [tuple(t) for t in S[s]]
L = lambda *ks: [dict(ID=str(i + 1), 文=k) for i, k in enumerate(ks)]
N = lambda ln, pos: dict(行=ln, 位置=pos)
AID = [dict(種類=P.MADE, 元=N("1", 5), 先=N("1", 6)), dict(種類=P.SAME, 元=N("1", 6), 先=N("2", 2)),
       dict(種類=P.SAME, 元=N("2", 2), 先=N("2", 4))]


def item(lines, aid, target):
    return dict(ID="x", 行=lines, 照会語="絞る", 対象=target, 補助の辺=aid)


def test_both_conditions_follow_the_tool_swap_with_sources():
    for k, tool in (("作る1", "道具1"), ("作る2", "道具2")):
        for c in P.CONDS:
            d = P.decide(item(L(k, "出す", "別件"), AID, N("2", 4)), parse, c)
            assert d["状態"] == P.HAVE and d["答え"] == tool
    a = P.decide(item(L("作る1", "出す"), AID, N("2", 4)), parse, "A")
    b = P.decide(item(L("作る1", "出す"), AID, N("2", 4)), parse, "B")
    assert a["数"] == dict(自動=1, 補助=3) and b["数"] == dict(自動=2, 補助=2)
    assert [e["取得"] for e in b["たどった辺"]] == [P.AUTO, P.AUTO]


def test_no_event_means_no_path():
    for c in P.CONDS:
        d = P.decide(item(L("出す", "別件"), [], N("1", 4)), parse, c)
        assert d["状態"] == P.NONE and d["理由"] == "出来事の行なし"


def test_condition_b_over_joins_a_modified_place_and_a_does_not():
    it = item(L("場所"), [], N("1", 6))
    assert P.decide(it, parse, "A")["理由"] == "できた物の辺なし"
    b = P.decide(it, parse, "B")
    assert b["答え"] == "道具1" and b["たどった辺"][0]["意味の判断"].startswith("していない")


def test_missing_same_edge_breaks_the_path():
    d = P.decide(item(L("作る1", "出す"), AID[:1], N("2", 4)), parse, "A")
    assert d["状態"] == P.NONE and d["理由"] == "対象までの経路なし"
    assert set(P.run([item(L("作る1", "出す"), AID, N("2", 4))], parse)["件"]["x"]) == set(P.CONDS)
