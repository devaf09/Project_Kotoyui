"""I49zzzu: 状況波（場面の波）を一緒に入れる案（作り物）。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzu_scene as U  # noqa: E402


def test_swapped_world_moves_only_odd_events():
    a, b = U.scene_of(32, 4), U.scene_of(32, 4, True)
    assert a.tolist() == [i // 8 for i in range(32)]
    assert all((a[i] != b[i]) == (i % 2 == 1) for i in range(32)) and sorted(np.bincount(b).tolist()) == [8, 8, 8, 8]


def test_binding_keeps_scene_and_adding_does_not():
    r = {x["持ち方"]: x for x in U.compare(64, 8, 1024)}
    assert r["結ぶ"]["場面を当てる"] == 1.0 and r["結ぶ"]["移した出来事が両方の世界で当たる"] == 1.0
    assert r["分ける"]["場面を当てる"] >= 0.95
    assert r["元だけ"]["場面を当てる"] == 0.125 and r["ただ足す"]["場面を当てる"] == 0.125
    assert 0.4 <= r["結ぶ"]["出来事を見分ける_違う場面を渡す"] <= 0.6 and r["結ぶ"]["出来事を見分ける_場面を渡す"] >= 0.99


def test_binding_does_not_raise_capacity():
    r = {x["持ち方"]: x for x in U.compare(1024, 8, 1024)}
    assert abs(r["結ぶ"]["出来事を見分ける_場面を渡す"] - r["元だけ"]["出来事を見分ける_場面を渡す"]) < 0.03
    assert r["結ぶ"]["出来事を見分ける_場面を渡さない"] < r["結ぶ"]["出来事を見分ける_場面を渡す"]
    assert r["ただ足す"]["出来事を見分ける_場面を渡す"] < r["元だけ"]["出来事を見分ける_場面を渡す"]
    assert r["結ぶ"]["場面を当てる"] < 0.9
