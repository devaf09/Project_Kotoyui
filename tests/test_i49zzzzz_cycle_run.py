"""完成試験 v1 の観測の道具の確かめ（部品は偽物を差し、観測点の並べ方だけを見る）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import i49zzzzz_cycle_run as C  # noqa: E402

keep = lambda rows, st: dict(行=(list(st["行"]) if st else []) + [r["ID"] + r["文"] for r in rows if r["文"] != "無"])
read = lambda st, q: dict(見た=list(st["行"]), 問い=q)
answer = lambda lines, q: dict(見た=list(lines), 問い=q)
SPEC = dict(初期=["a", "b"], 初期の問い=["q1"], 分岐=dict(A=["c"], C=[], D=["無"]), 問い=["q1", "q2"], 後の入力=["無", "e"],
            未見=dict(U1=["u"], U2=["v"]), 未見の問い=["q3"], 未見の元=["A", "C"])


def test_points_and_branches_are_independent_copies():
    o = C.observe(SPEC, keep, read, answer)
    assert list(o) == ["初期", "A・直前", "A・直後", "A・後の入力の後", "C・直前", "C・直後", "C・後の入力の後",
                       "D・直前", "D・直後", "D・後の入力の後", "A・U1", "A・U2", "C・U1", "C・U2"]
    assert o["初期"]["状態"] == ["1a", "2b"] and list(o["初期"]["問い"]) == ["q1"]
    assert o["A・直前"]["状態"] == ["1a", "2b"] and o["A・直後"]["状態"] == ["1a", "2b", "3c"]
    assert o["C・直後"]["状態"] == ["1a", "2b"] and o["D・直後"]["状態"] == ["1a", "2b"] and o["D・直後"]["受けた行"] == ["a", "b", "無"]
    assert o["A・後の入力の後"]["状態"] == ["1a", "2b", "3c", "5e"] and o["C・後の入力の後"]["状態"] == ["1a", "2b", "4e"]
    assert o["A・U1"]["状態"] == ["1a", "2b", "3c", "4u"] and o["C・U2"]["状態"] == ["1a", "2b", "3v"]


def test_two_columns_see_different_things_and_added_rows_are_reported():
    o = C.observe(SPEC, keep, read, answer)
    p = o["A・直後"]
    assert p["足された状態の行"] == ["3c"] and o["C・直後"]["足された状態の行"] == [] and o["初期"]["足された状態の行"] == ["1a", "2b"]
    assert p["問い"]["q2"]["入口"] == dict(見た=["a", "b", "c"], 問い="q2") and p["問い"]["q2"]["診断"] == dict(見た=["1a", "2b", "3c"], 問い="q2")
    assert list(o["A・U1"]["問い"]) == ["q3"] and o["A・U1"]["足された状態の行"] == ["4u"]
