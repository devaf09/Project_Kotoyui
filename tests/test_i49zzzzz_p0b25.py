"""I49zzzzz P0-B の続き（掲示板 #309・#311: 対象に合う部分を渡した時の候補の区別）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい資料で確かめる。
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b25 as B  # noqa: E402

MAT = dict(候補={"丙": "丙の持ち物", "寺": "寺の物", "不明": "持ち主は不明"},
           版={v: {"08 全文": "青い桶は丙の持ち物で、赤い桶は寺の物だった。", "対象の部分": "青い桶は丙の持ち物で", "取り違えの部分": "赤い桶は寺の物だった。"} for v in "ABC"},
           意味の正解={v: {"08 全文": "丙", "対象の部分": "丙", "取り違えの部分": "寺"} for v in "ABC"})


def test_pick_and_tie():
    assert B.pick({"a": 2.0, "b": 1.0}) == ("a", ["a"])
    assert B.pick({"a": 2.0, "b": 2.0, "c": 0.0}) == (B.TIE, ["a", "b"])
    assert B.ranks({"a": 2.0, "b": 2.0, "c": 0.0}) == {"a": 1, "b": 1, "c": 3}


def test_measure_shape():
    m = B.measure(MAT)
    assert m["候補"] == ["丙", "寺", "不明"]
    for v in "ABC":
        for inp in B.INPUTS:
            for x in m["版"][v][inp]["検索器"].values():
                assert set(x["点"]) == {"丙", "寺", "不明"}
                assert x["選んだ候補"] in ("丙", "寺", "不明", B.TIE)
    g = m["版"]["A"]["対象の部分"]["検索器"][B.SEARCHERS[1]]
    assert g["選んだ候補"] == "丙"


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_対象の部分を渡した時の候補の区別（#309・#311）"]["結果"]
    for v in "ABC":
        for inp in B.INPUTS:
            y = N["版"][v][inp]
            picks = {x["選んだ候補"] for x in y["検索器"].values()}
            assert len(picks) == 1 and B.TIE not in picks
            if inp != "08 全文":
                assert picks == {y["対象に合う候補"]}
    assert N["版"]["A"]["08 全文"]["検索器"][B.SEARCHERS[1]]["選んだ候補"] == "共用の備品"
    assert N["版"]["C"]["08 全文"]["検索器"][B.SEARCHERS[0]]["選んだ候補"] == "持ち主は不明"
