"""I49zzzzz P0-B の続き（掲示板 #284: 照応を外から渡す上限診断）の確かめ。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b22 as B  # noqa: E402


def test_same_and_pick():
    assert B.same_num(["ab", "ab"]) == 1.0 and B.same_num(["ab", "cd"]) == 0.0
    assert abs(B.same_key(["ab", "ab"]) - 1.0) < 1e-5 and B.same_key(["ab", "cd"]) < 0.5
    p = B.pick(["x1", "x1"], {"甲": ["ab", "ab"], "乙": ["ab", "cd"]}, B.same_num)
    assert p["選んだ過去"] == "甲"
    p = B.pick(["x1", "x1"], {"甲": ["ab", "ab"], "乙": ["cd", "cd"]}, B.same_num)
    assert p["選んだ過去"] == B.HOLD


def test_run_shape():
    s = {"注記": {"過去": {"甲": ["aa1", "aa1"], "乙": ["bb2", "cc3"]}, "未知": {"A": ["dd4", "dd4"], "B": ["ee5", "ff6"]}},
         "置き換えた注記": {"過去": {"甲": ["gg7", "gg7"], "乙": ["hh8", "ii9"]}, "未知": {"A": ["jj1", "jj1"], "B": ["kk2", "ll3"]}},
         "正しい過去の事例": {"A": "甲", "B": "乙"}}
    r = B.run(s)
    assert r["元の ID"]["① 数値参照"]["未知"]["A"]["成否"] and r["元の ID"]["① 数値参照"]["未知"]["B"]["成否"]
    assert set(r["置き換えで選択が保たれた"]) == {"① 数値参照", "② 記号の鍵"} and r["元の ID"]["異なる ID の鍵の近さ"]["組"] == 15


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_照応を外から渡す上限診断（#284）"]["結果"]
    for ids in ("元の ID", "置き換えた ID"):
        for m in ("① 数値参照", "② 記号の鍵"):
            for u in ("A", "B"):
                assert N[ids][m]["未知"][u]["成否"] and N[ids][m]["未知"][u]["競合との差"] > 0.9
        assert N[ids]["異なる ID の鍵の近さ"]["近さが 1 の組"] == 0 and N[ids]["異なる ID の鍵の近さ"]["一番大きい値"] < 0.05
    assert all(N["置き換えで選択が保たれた"].values())
