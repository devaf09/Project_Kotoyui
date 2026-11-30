"""I49zzzs: 作業と状態の組を波で持つ（作り物で確かめる）。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzs_bind_state as M  # noqa: E402


def test_waves_are_unit_phase_and_better_separated_than_plain_roots():
    w = M.waves(8, 64)
    assert w.dtype == np.complex64 and np.allclose(np.abs(w), 1.0, atol=1e-5)
    c = M.key_check(160, 1024)
    assert c["平方根だけ_I49zzs"][0] > 0.9          # 前の作りは、記号が多いと、ほとんど同じ波の組が出る
    assert c["三乗"][0] < 0.25 and abs(c["三乗"][1] - c["見込み"][1]) < 0.005


def test_add_only_cannot_tell_the_pair_apart():
    for k in (2, 4):
        d = M.pair_same(k, 256)
        assert d[M.ADD] == 0.0 and d[M.BIND] > 1.0   # 足すだけは A と B が同じ波。結んで足すと別の波
    x = M.score_world(4, 256, how=M.ADD)
    assert x["作業から状態"] == 0.25                  # どの作業を聞いても同じ答えになる


def test_bind_reads_back_when_load_is_small_and_breaks_when_dims_are_small():
    for similar in (False, True):
        x = M.score_world(8, 1024, similar)
        assert x["作業から状態"] == 1.0 and x["状態から作業"] == 1.0 and x["状態から作業_当てはまる物が複数"] == 1.0, similar
    assert M.score_world(32, 16)["作業から状態"] < 0.8
    assert M.score_world(8, 16, how=M.TABLE)["作業から状態"] == 1.0
    assert M.score_world(8, 1024, True)["鍵の近さの一番大きい値"] > 0.3 > M.score_world(8, 1024)["鍵の近さの一番大きい値"]


def test_similar_keys_need_even_count():
    import pytest
    with pytest.raises(ValueError):
        M.task_keys(3, 64, similar=True)


def test_update_forms():
    plain = M.update_world(4, 1024, 0, M.PLAIN)
    assert 0.2 < plain["古い状態を返す"] < 0.8 and plain["替えていない作業の当たり"] == 1.0      # 足すだけは、古い状態と新しい状態が同じ大きさで残る
    for how in (M.ORACLE, M.SELF):
        x = M.update_world(4, 1024, 8, how)
        assert x["新しい状態を返す"] == 1.0 and x["古い状態を返す"] == 0.0 and x["替えていない作業の当たり"] == 1.0, how
    slow, fast = M.update_world(4, 1024, 32, M.FADE, 32), M.update_world(4, 1024, 32, M.FADE, 2)
    assert slow["新しい状態を返す"] == 1.0 and fast["新しい状態を返す"] == 1.0
    assert fast["替えていない作業の当たり"] < slow["替えていない作業の当たり"]                 # 速く薄めるほど、替えていない作業を忘れる


def test_text_keys_follow_shared_wording():
    a, b, c = M.text_key("値札を貼るのは済んだ", 1024), M.text_key("値札を貼るのは止めた", 1024), M.text_key("箱を運ぶ話をしよう", 1024)
    ov = lambda x, y: float(np.real(np.vdot(x, y)) / 1024)
    assert np.allclose(np.abs(a), 1.0, atol=1e-5) and ov(a, b) > 0.3 > abs(ov(a, c))
    r = M.text_key_overlap([[("札", "値札を貼るのは済んだ"), ("札", "値札を貼るのは止めた"), ("箱", "箱を運ぶ話をしよう")]])
    assert r["同じ作業の行どうし"]["組"] == 1 and r["違う作業の行どうし"]["組"] == 2 and r["分かれ具合"] == 1.0
