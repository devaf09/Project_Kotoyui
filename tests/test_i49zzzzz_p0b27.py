"""I49zzzzz P0-B の続き（掲示板 #319: 接続の言い方だけを替えた対照）の確かめ。文はリポジトリに無いので、手で書いた語の並びで確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b27 as B  # noqa: E402
from test_i49zzzzz_p0b26 import TOKS  # noqa: E402


def test_pred_kept_reports_dep_and_head():
    assert B.pred_kept(TOKS, "背負う") == [dict(掛かり方="advcl", 節の頭か=True)]
    fixed = [t if t[1] != "背負う" else (6, "背負う", "VERB", 5, "fixed", "背負い") for t in TOKS]
    assert B.pred_kept(fixed, "背負う") == [dict(掛かり方="fixed", 節の頭か=False)]
    assert B.pred_kept(TOKS, "運ぶ") == []


def test_measure_adds_pred_record():
    m = B.measure({"s1": TOKS}, {"青": "青い桶", "赤": "赤い桶"}, "背負う", {"s1": "青"})
    assert m["文"]["s1"]["問いの述語の語"][0]["節の頭か"] and m["合った数"] == 1


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_接続の言い方だけを替えた対照（#319）"]["結果"]
    assert N["S1とS2は170節と同じ"] and N["合った数"] == 2 and N["保留の数"] == 2
    for s in ("S1", "S2"):
        assert N["文"][s]["問いの述語の語"] == [dict(掛かり方="fixed", 節の頭か=False)]
    for s, want in (("T1", "候補甲"), ("T2", "候補乙")):
        assert N["文"][s]["問いの述語の語"] == [dict(掛かり方="advcl", 節の頭か=True)]
        assert N["文"][s]["外側の読み取り"] == want
