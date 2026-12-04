"""I49zzzzz P0-B の続き（掲示板 #281: 事例の選択と結果の受け渡しを分ける）の確かめ。文はリポジトリに無いので、仕組みは小さい場面で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b21 as B  # noqa: E402


def test_hand_over_and_run():
    assert B.hand_over(None, {"甲": "x"}) == B.HOLD and B.hand_over("甲", None) == B.HOLD and B.hand_over("甲", {"甲": "x"}) == "x"
    s = {"過去の事例": {"甲": "あかい はこ を あけた", "乙": "しろい いぬ が はしった"}, "問い": "どうなる？",
         "未知の事例": {"A": "あかい はこ を しめた", "B": "しろい いぬ が ねた"},
         "正しい過去の事例": {"A": "甲", "B": "乙"}, "結果表": {"世界1": {"甲": "◇", "乙": "○"}, "世界2": {"甲": "○", "乙": "◇"}}}
    r = B.run(s)
    g = B.SEARCHERS[1]
    assert r["切り替わり"][g]
    for w in r["世界"].values():
        for u in ("A", "B"):
            x = w[u]
            assert x["受け渡しの検算"]["印"] == x["正しい印"] and x["対照_結果を伏せる"] == B.HOLD
            assert x["受け渡し"][g]["印が合う"] and x["受け渡し"][g]["根拠が合う"]
    assert r["世界"]["世界1"]["A"]["正しい印"] != r["世界"]["世界2"]["A"]["正しい印"]


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_事例の選択と結果の受け渡し（#281）"]["結果"]
    assert not any(N["切り替わり"].values())
    for u in ("A", "B"):
        for col in B.SEARCHERS:
            assert N["検索"][u][col]["首位"] == ["乙"]
    for w in N["世界"].values():
        for col in B.SEARCHERS:
            assert not w["A"]["受け渡し"][col]["根拠が合う"] and not w["A"]["受け渡し"][col]["印が合う"]
            assert w["B"]["受け渡し"][col]["根拠が合う"] and w["B"]["受け渡し"][col]["印が合う"]
        for u in ("A", "B"):
            assert w[u]["受け渡しの検算"]["印"] == w[u]["正しい印"] and w[u]["対照_結果を伏せる"] == B.HOLD
