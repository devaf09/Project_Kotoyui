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
