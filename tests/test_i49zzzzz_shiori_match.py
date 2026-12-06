"""栞・出来事の照合 v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_match as M  # noqa: E402


def give(a, pa, b, o):
    return [(1, a, "NOUN", 7, "nsubj", a), (2, pa, "ADP", 1, "case", pa), (3, b, "NOUN", 7, "obl", b), (4, "に", "ADP", 3, "case", "に"),
            (5, o, "NOUN", 7, "obj", o), (6, "を", "ADP", 5, "case", "を"), (7, "置く", "VERB", 0, "ROOT", "置い")]


S = {"q": give("甲", "は", "乙", "札"), "x": give("甲", "が", "乙", "札"), "y": give("乙", "が", "甲", "札"), "z": give("甲", "が", "乙", "鍋")}
parse = lambda s: [tuple(t) for t in S[s]]


def rows(res, m):
    return {r["行"]: (r["点"], r["順位"], r["同点の数"], r["欠落"]) for r in res["候補"][m]["行"]}


def test_words_tie_but_roles_separate_and_order_is_not_used():
    a = M.match("q", [dict(行=1, 文="y"), dict(行=2, 文="z"), dict(行=3, 文="x")], parse)
    b = M.match("q", [dict(行=1, 文="x"), dict(行=2, 文="y"), dict(行=3, 文="z")], parse)
    assert rows(a, M.MODES[0]) == {1: (4, 1, 2, []), 2: (3, 3, 1, ["札"]), 3: (4, 1, 2, [])}
    assert rows(a, M.MODES[1])[3] == (4, 1, 1, []) and rows(a, M.MODES[1])[1][0] == 2
    assert rows(b, M.MODES[1])[1] == (4, 1, 1, [])


def test_missing_can_still_rank_first():
    r = rows(M.match("q", [dict(行=1, 文="y"), dict(行=2, 文="z")], parse), M.MODES[1])
    assert r[2] == (3, 1, 1, [["obj", "札"]]) and r[1][0] == 2
