"""I49zzzzz 段 8 の下調べ（初回に読み落とした一言を一度読み直す）の確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_reread as X  # noqa: E402


def _counts():
    return {m: v["数"] for m, v in X.measure().items()}


def test_world_shape():
    rows = X.world()
    assert len(rows) == 15
    assert sum(r["種類"] == "反転" for r in rows) == 6
    assert {r["正解"] for r in rows if r["種類"] == "反転"} == set(X.TASKS)
    assert all(r["正解"] is None for r in rows if r["種類"] == "無い")


def test_reference_saves_all_flips_and_breaks_none():
    c = _counts()[X.METHODS[3]]
    assert c["種類ごとの当たり"]["反転"] == "6 / 6"
    assert c["壊した"] == 0 and c["誤り"] == 0
    assert c["種類ごとの保留"]["無い"] == 3


def test_rereading_same_utterance_only_inflates():
    res = X.measure()
    c = res[X.METHODS[1]]["数"]
    assert c["救った"] == 0 and c["壊した"] == 0
    assert c["同じ情報で点差だけ膨らんだ"] == 6
    for r in X.world():
        first, again = res[X.METHODS[0]]["行ごと"][r["ID"]], res[X.METHODS[1]]["行ごと"][r["ID"]]
        assert first["後"] == again["後"]
        assert abs(again["点差"][1]) == 2 * abs(first["点差"][1])


def test_self_selection_only_finds_nearest_clue():
    res = X.measure()[X.METHODS[2]]["行ごと"]
    for r in X.world():
        if r["種類"] == "反転":
            near = r["手掛かりの番号"] == len(r["発話"]) - 2
            assert (res[r["ID"]]["後"] == "当たり") == near


def test_pick_unread_sees_only_roles_and_read_set():
    utts = [("a", "問い"), ("b", "発話"), ("c", "発話")]
    assert X.pick_unread(utts, {2}) == 1
    assert X.pick_unread(utts, {1, 2}) is None


def test_no_double_registration_in_reread():
    mem = X.diaries()
    before = repr(mem)
    for r in X.world():
        for m in X.METHODS:
            X.run(r, mem, m, ref=r["手掛かりの番号"])
    assert repr(mem) == before
    r = X.world()[0]
    assert X.run(r, mem, X.METHODS[1])["読んだ発話の種類"] == 1


def _c2(rows=None):
    return {m: v["数"] for m, v in X.measure2(rows).items()}


def test_dedup_reread_equals_first_read():
    mem = X.diaries()
    before = repr(mem)
    for r in X.world2() + X.world_wiring():
        a, b = X.run2(r, mem, X.METHODS2[0]), X.run2(r, mem, X.METHODS2[1])
        assert (a["答え"], a["点差"], a["作業点"]) == (b["答え"], b["点差"], b["作業点"])
    assert repr(mem) == before


def test_content_selector_tie_adds_nothing():
    mem = X.diaries()
    for r in X.world2():
        if r["種類"] == "紛らわしい別件":
            j, looked = X.pick_by_content(r, mem, {len(r["発話"]) - 1})
            assert j is None and looked == 3


def test_content_selector_counts_on_new_pairs():
    c = _c2()
    s = c[X.METHODS2[3]]
    assert (s["正しい発話を選べた"], s["保留→正解"], s["誤対象→正解"], s["正解→保留"], s["不要な追加"]) == (4, 2, 2, 2, 0 + 2)
    assert s["選ぶために調べた件数"] == 30 and s["読んで足した件数"] == 6
    n = c[X.METHODS2[2]]
    assert n["保留→誤対象"] == 2
    ref = c[X.METHODS2[4]]
    assert ref["当たり"] == 10 and ref["正解→保留"] == 0 and ref["正解→誤対象"] == 0
