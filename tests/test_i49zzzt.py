"""I49zzzt: 取り外せる資料の記録の部品（作り物で確かめる）。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzt_shelf as T  # noqa: E402


def test_perm_is_a_permutation():
    for d in (64, 1000, 4096):
        assert sorted(T.perm_index(d).tolist()) == list(range(d))


def test_role_phase_cannot_tell_left_from_right_but_permutation_can():
    r = T.order_check(1024)
    assert r["左の席の位相"] == 0.0 and r["決まった並べ替え"] > 1.0      # 掛け算は入れ替えても同じ。並べ替えを挟むと別の波
    assert r["左の語から右の語を引く"] == 1.0 and r["順が逆の問いで相手が出る"] < 0.2


def test_capacity_falls_with_load():
    small, big = T.present_score(64, 1024), T.present_score(4096, 1024)
    assert small["分けられる割合"] == 1.0 and big["分けられる割合"] < 0.8
    assert abs(big["入っていない語の点の散らばり"] - big["見込みの雑音"] / np.sqrt(2)) < 0.2     # 雑音は √(足した数 ÷ 次元) の形（実部だけなので ÷ √2）


def test_remove_one_book():
    r = T.shelf_check(1024, n_books=4, words_per_book=32, cycles=10)
    assert r["外す前_外す本の語の点"] > 0.8 and abs(r["外した後_外した本の語の点"]) < 0.2
    assert abs(r["外した後_残る本の語の点"] - r["外す前_残る本の語の点"]) < 0.1
    assert r["外した直後の誤差"] < 1e-5 and r["足して外すを 10 回の後の誤差"] < 1e-5
