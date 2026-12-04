"""I49zzzzz P0-B の続き（掲示板 #262、固定点 #263: 見つけた行の前後を読む）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめ、一度だけ数えた行の集合は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b16 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_見つけた行の前後を読む（#262）"]["結果"]


def test_window_and_top_n():
    ids = [f"{i:02d}" for i in range(1, 17)]
    assert B.window(ids, "01") == ["01", "02"] and B.window(ids, "16") == ["15", "16"] and B.window(ids, "05") == ["04", "05", "06"]
    t = B.top_n({"a": 3.0, "b": 2.0, "c": 2.0, "d": 1.0}, 2)
    assert t == dict(確実に入る行=["a"], 境目の同点の行=["b", "c"], 境目の同点の件数=2, 境目から入る数=1)
    c = B.cover(["01", "02"], [["01", "02"], ["01", "03"]], ["01", "03"])
    assert c["組ごと"] == {"01・02": True, "01・03": False} and c["読んだ行の数"] == 2


def test_once_counted_numbers():
    for x in N["結果"].values():
        assert x["起点"] == ["04"] and x["和集合"]["取得集合"] == ["03", "04", "05"]
        assert x["和集合"]["行ごと"] == {"05": True, "06": False, "07": False} and not any(x["和集合"]["組ごと"].values())
        assert not x["対照"]["確実に入る行での回収"]["行ごと"]["06"]
    up = N["上限診断"]
    assert up["取得集合"] == ["04", "05", "06"] and up["組ごと"] == {"05・06": True, "05・07": False}
