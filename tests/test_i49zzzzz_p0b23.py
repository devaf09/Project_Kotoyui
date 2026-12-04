"""I49zzzzz P0-B の続き（掲示板 #287: 本文の名詞句をそのまま渡す）の確かめ。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b23 as B  # noqa: E402


def test_exact_missing_and_shape():
    assert B.exact(["あい", "あい"]) == 1.0 and B.exact(["あい", "うえ"]) == 0.0
    assert B.degenerate("あ") and B.degenerate("") and not B.degenerate("あい")
    right = {"A": "甲", "B": "乙"}
    bad = {"過去": {"甲": ["あ", "あ"], "乙": ["いう", "えお"]}, "未知": {"A": ["かき", "かき"], "B": ["くけ", "こさ"]}}
    assert B.run_once(bad, right, B.exact) == dict(欠測の事例=["甲"])
    ids = {"過去": {"甲": ["aa1", "aa1"], "乙": ["bb2", "cc3"]}, "未知": {"A": ["dd4", "dd4"], "B": ["ee5", "ff6"]}}
    r = B.run(ids, ids, right)
    assert r["表記の完全一致"]["本文の名詞句"]["未知"]["A"]["成否"] and r["切り替わり"]["表記の完全一致"]["本文の名詞句"]


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_本文の名詞句をそのまま渡す（#287）"]["結果"]
    ex, s = N["表記の完全一致"], N["S の鍵の内積"]
    assert all(ex["本文の名詞句"]["未知"][u]["選んだ過去"] == B.HOLD for u in ("A", "B"))
    assert s["本文の名詞句"]["未知"]["A"]["選んだ過去"] == s["本文の名詞句"]["未知"]["B"]["選んだ過去"] == "乙"
    assert not s["本文の名詞句"]["未知"]["A"]["成否"] and s["本文の名詞句"]["未知"]["B"]["成否"]
    for m in (ex, s):
        assert all(m["個体 ID（166 節）"]["未知"][u]["成否"] for u in ("A", "B"))
