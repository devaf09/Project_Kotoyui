"""I49zzzzz P0-B の続き（掲示板 #232、固定点 #233: 16 行・2 束の短い診断）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい資料で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b10 as B  # noqa: E402
import i49zzzzz_p0b9 as B9  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_16行2束の短い診断（#232）"]["結果"]


def test_mechanics_with_own_text():
    data = dict(T="朝いちばんに、甲は乙に青い箱を渡した。", C="次の朝に、丙は乙に青い箱を渡した。", 問い={"問い1": "朝いちばんに青い箱を渡したのは誰？"},
                F=[f"{i} 番の札は白い札だった。" for i in range(300)])
    m = B.measure(data)
    assert list(m["版"]) == ["版1", "版2", "版3", "版4"]
    for v in m["版"].values():
        assert len(v["並び"]) == 16 and sorted(v["並び"]) == sorted(m["版"]["版1"]["並び"])
        for k in B9.PARENTS:
            x = v[k]
            assert x["束の行の数"] == [8, 8] and x["Tの束"] != x["Cの束"]
            assert all(abs(x["分子"][r] / x["分母"][r] - x["点"][r]) < 1e-4 for r in "TC")
    for a, b in (("版1", "版2"), ("版3", "版4")):
        for k in B9.PARENTS:
            assert m["版"][a][k]["点"] == m["版"][b][k]["点"] and m["版"][a][k]["Tの束"] != m["版"][b][k]["Tの束"]


def test_once_counted_numbers():
    v = N["版"]
    for name in v:
        for k in B9.PARENTS:
            x = v[name][k]
            assert x["残した束の中身"] == "T の束" and x["葉で選んだ行"] == "T" and x["首位同点の数"] == 1 and x["点差_T引くC"] > 0
            assert x["平ら"]["選んだ行"] == "T" and x["束の行の数"] == [8, 8]
    for a, b in (("版1", "版2"), ("版3", "版4")):
        for k in B9.PARENTS:
            assert v[a][k]["点"] == v[b][k]["点"]
    assert v["版1"]["数え"]["分子"] == v["版3"]["数え"]["分子"] == {"T": 8.0, "C": 7.0}
    assert v["版1"]["数え"]["分母"] != v["版3"]["数え"]["分母"]
