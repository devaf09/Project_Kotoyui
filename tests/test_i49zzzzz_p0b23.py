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
