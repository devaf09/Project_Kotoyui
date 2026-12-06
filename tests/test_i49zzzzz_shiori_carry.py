"""栞・向き付き対応の当て v0.1 の確かめ（手で書いた語の並び、架空）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_carry as C  # noqa: E402
import i49zzzzz_shiori_roles as R  # noqa: E402


def sent(a, pa, b, pb, o, v):
    return [(1, a, "NOUN", 7, "nsubj", a), (2, pa, "ADP", 1, "case", pa), (3, b, "NOUN", 7, "obl", b), (4, pb, "ADP", 3, "case", pb),
            (5, o, "NOUN", 7, "obj", o), (6, "を", "ADP", 5, "case", "を"), (7, v, "VERB", 0, "ROOT", v)]


S = {
    "q": sent("甲", "は", "乙", "に", "札", "置く"),
    "t前": sent("丙", "が", "丁", "に", "鍋", "置く"), "t後": sent("丁", "が", "丙", "から", "鍋", "拾う"),
    "x": sent("乙", "が", "甲", "から", "札", "拾う"), "y": sent("甲", "が", "乙", "から", "札", "拾う"),
    "z": sent("乙", "が", "甲", "から", "皿", "拾う"), "w": sent("乙", "が", "甲", "から", "札", "奪う"),
}
parse = lambda s: [tuple(t) for t in S[s]]
PAIRS = [dict(ID="T1", 前="t前", 後="t後")]


def state():
    st = R.new_state()
    R.learn(st, PAIRS, parse)
    return st


def cand():
    return [dict(ID=i, 行=n + 1, 文=s) for n, (i, s) in enumerate([("x", "x"), ("y", "y"), ("z", "z"), ("w", "w")])]


def test_fires_only_on_exact_keys_and_keeps_raw_particle():
    r = {c["ID"]: c for c in C.carry(state(), "q", cand(), parse)["候補"]}
    sup = lambda i: {n["原形"]: n["支持"] for n in r[i]["名詞"]}
    # 乙: (置く, obl, に) → (拾う, nsubj, が) は表に 1。甲: 問いの は は が に直さないので 0。
    assert sup("x") == {"乙": 1, "甲": 0, "札": 1}
    assert sup("y") == {"甲": 0, "乙": 0, "札": 1}
    assert sup("z") == {"乙": 1, "甲": 0, "皿": 0}
    assert sup("w") == {"乙": 0, "甲": 0, "札": 0}
    x = r["x"]["名詞"][0]
    assert x["発火した対応"] == [["置く", "obl", "に"], ["拾う", "nsubj", "が"]] and x["出典"]["経験の対"] == 1
    assert r["y"]["名詞"][0]["発火した対応"] is None and r["y"]["名詞"][0]["出典"] is None


def test_item_match_and_original_ranks_are_separate_columns():
    res = C.carry(state(), "q", cand(), parse)
    r = {c["ID"]: c for c in res["候補"]}
    assert [r[i]["品物の一致"] for i in "xyzw"] == [True, True, False, True]
    assert r["x"]["元の順位"][C.M.MODES[0]][0] == 3 and r["z"]["元の順位"][C.M.MODES[0]][0] == 2
    assert res["選択"] == "しない" and "材料の重なり" not in res


def test_overlap_with_table_material():
    o = C.carry(state(), "q", cand(), parse, PAIRS)["材料の重なり"]
    assert o["問いと同じ文が表の材料に有る"] is False
    assert {c["ID"]: c["同じ動詞の対を持つ材料の対"] for c in o["候補"]} == {"x": ["T1"], "y": ["T1"], "z": ["T1"], "w": []}
    assert not any(c["同じ文が表の材料に有る"] for c in o["候補"])
