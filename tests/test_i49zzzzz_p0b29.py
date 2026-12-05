"""I49zzzzz P0-B の続き（掲示板 #327: 近傍取得の 2 条件を別の会話に固定して当てる）の確かめ。文はリポジトリに無いので、自分で作った点で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b29 as B  # noqa: E402

IDS = ["1", "2", "3", "4", "5"]


def test_near_top_clips_and_unions_ties():
    assert B.near_top({"1": 0.0, "2": 0.0, "3": 0.0, "4": 0.0, "5": 2.0}, IDS)["返した行"] == ["4", "5"]
    r = B.near_top({"1": 2.0, "2": 0.0, "3": 0.0, "4": 2.0, "5": 0.0}, IDS)
    assert r["返した行"] == ["1", "2", "3", "4", "5"] and r["起点"] == ["1", "4"]


def test_top2_prev_adds_predecessors_once():
    r = B.top2_prev({"1": 0.0, "2": 0.0, "3": 1.0, "4": 3.0, "5": 0.0}, IDS)
    assert r["起点"] == ["3", "4"] and r["返した行"] == ["2", "3", "4"] and r["足した行"] == ["2"]
    r = B.top2_prev({"1": 3.0, "2": 0.0, "3": 0.0, "4": 0.0, "5": 0.0}, IDS)
    assert r["返した行"] == IDS


def test_flat_same_records_ties():
    assert B.flat_same({"1": 2.0, "2": 0.0, "3": 0.0}, 2)["同じ行数に成った"] is False
    assert B.flat_same({"1": 2.0, "2": 1.0, "3": 0.0}, 2)["同じ行数に成った"] is True


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_近傍取得の2条件を別の会話に固定して当てる（#327）"]["結果"]["結果"]
    S, G = B.SEARCHERS
    for col in (S, G):
        assert N[col]["首位の前後1"]["返した行"] == ["7", "8"]
    assert N[S]["上位2行とそれぞれの直前"]["返した行"] == ["2", "3", "7", "8"]
    assert N[S]["上位2行とそれぞれの直前"]["同じ行数の平ら"]["返した行"] == ["8", "3", "5", "6"]
    assert N[G]["上位2行とそれぞれの直前"]["返した行の数"] == 8
    assert N[G]["首位の前後1"]["同じ行数の平ら"]["同じ行数に成った"] is False
