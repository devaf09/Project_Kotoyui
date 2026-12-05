"""I49zzzzz P0-B の続き（掲示板 #402: 同じ後報を二つの候補集合へ並べる）の確かめ。文は手で作る。"""
import copy
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_attach as A  # noqa: E402
import i49zzzzz_p0b41 as Q  # noqa: E402

INP = dict(会話="X",
           用件=[dict(名="草取り", 問い="草取りはどう？", 日誌="草取りで草を抜いた。"), dict(名="棚拭き", 問い="棚拭きはどう？", 日誌="棚拭きで棚を拭いた。")],
           記録=[dict(名="R1", 文="東の草取りで鎌を使った。"), dict(名="R2", 文="西の草取りで鎌を使った。")],
           後報=[dict(番号="X.後01", 話者="甲", 文="東の続きで草も抜いた。"), dict(番号="X.後02", 話者="甲", 文="追加です。")])


def test_rows_by_number_and_sets():
    rows = Q.observe(INP)
    assert [r["番号"] for r in rows] == ["X.後01", "X.後02"]
    for r in rows:
        assert set(r[Q.SETS[0]]) == set(A.METHODS2) and set(r[Q.SETS[1]]) == set(A.METHODS2)
        assert all(v["選んだ"] in ("草取り", "棚拭き", Q.HOLD) for v in r[Q.SETS[0]].values())
        assert all(v["選んだ"] in ("R1", "R2", Q.HOLD) for v in r[Q.SETS[1]].values())


def test_each_report_read_independently():
    rows = Q.observe(INP)
    one = Q.observe(dict(INP, 後報=INP["後報"][1:]))
    assert rows[1][Q.SETS[0]] == one[0][Q.SETS[0]] and rows[1][Q.SETS[1]] == one[0][Q.SETS[1]]
    rev = Q.observe(dict(INP, 後報=INP["後報"][::-1]))
    assert rev[0] == rows[1] and rev[1] == rows[0]


def test_cues_pick_and_hold():
    rows = Q.observe(INP)
    cue = A.METHODS2[2]
    assert rows[0][Q.SETS[1]][cue]["選んだ"] == "R1"
    assert rows[1][Q.SETS[0]][cue]["選んだ"] == Q.HOLD and rows[1][Q.SETS[1]][cue]["選んだ"] == Q.HOLD


def test_input_not_changed_and_labels():
    inp = copy.deepcopy(INP)
    rows = Q.observe(inp)
    assert inp == INP
    lab = Q.label(rows, inp)
    s = str(lab)
    assert "草取り" not in s and "棚拭き" not in s and "東" not in s
    assert lab[0][Q.SETS[0]][A.METHODS2[2]]["選んだ"] in ("用件1", "用件2", Q.HOLD)
