"""I49zzzzz P0-B の続き（掲示板 #330: 起点の本文で引き直して根拠へ戻れるか）の確かめ。文はリポジトリに無いので、自分で作った会話で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b30 as B  # noqa: E402

MAT = dict(行={"1": "甲「赤い桶は寺の物だよ。」", "2": "乙「赤い桶、朝の荷に積めた？」", "3": "甲「鍵は棚だよ。」", "4": "乙「朝の荷の話だけど、午後に運ぶね。」"},
           問い="乙は午後に何を運ぶ？", 見る行=["1", "2"], 参考の起点="2")


def test_from_row_excludes_start_and_ranks_watch():
    rows = list(MAT["行"].items())
    for col in B.SEARCHERS:
        r = B.from_row(col, rows, "2", ["1", "2"])
        assert "2" not in r["点"] and set(r["見る行の順位"]) == {"1"}
        lo, hi = r["見る行の順位"]["1"]
        assert 1 <= lo <= hi <= 3


def test_measure_shape():
    m = B.measure(MAT)
    for x in m["結果"].values():
        assert [s["起点"] for s in x["本体_本文の起点"]] == x["第1回の首位"]
        assert x["参考_人が渡した起点"]["起点"] == "2"
