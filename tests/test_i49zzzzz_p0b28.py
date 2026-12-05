"""I49zzzzz P0-B の続き（掲示板 #322: 短い会話で上位 2 行・4 行）の確かめ。文はリポジトリに無いので、自分で作った小さい会話で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b28 as B  # noqa: E402


def test_top_k_keeps_boundary_ties():
    sc = {"1": 0.0, "2": 3.0, "3": 1.0, "4": 1.0, "5": 0.0}
    t = B.top_k(sc, 2)
    assert t["返した行"] == ["2", "3", "4"] and t["境界で同点の行の数"] == 2
    t4 = B.top_k(sc, 4)
    assert t4["返した行の数"] == 5 and t4["境界の点"] == 0.0


def test_measure_shape():
    mat = dict(行={"1": "甲「箱を運んだ。」", "2": "乙「鍵は棚にある。」", "3": "甲「棚の鍵を返して。」"}, 問い="乙は鍵をどこに返す？")
    m = B.measure(mat)
    for x in m["結果"].values():
        assert len(x["順位表"]) == 3 and set(x["上位2行"]["返した行"]) <= set(x["順位表"])


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_短い会話で上位2行と4行（#322）"]["結果"]["結果"]
    S, G = B.SEARCHERS
    assert N[S]["上位2行"]["返した行"] == ["8", "3"] and N[S]["上位4行"]["返した行"] == ["8", "3", "6", "7"]
    assert N[S]["順位表"][-1] == "2"
    assert N[G]["上位2行"]["返した行"] == ["8", "6"]
    assert N[G]["上位4行"]["返した行の数"] == 8 and N[G]["上位4行"]["境界で同点の行の数"] == 6
