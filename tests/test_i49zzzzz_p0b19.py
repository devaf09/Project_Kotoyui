"""I49zzzzz P0-B の続き（掲示板 #271: 似て非なる答えの対）の確かめ。文はリポジトリに無いので、仕組みは小さい場面で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b19 as B  # noqa: E402


def test_where_and_shape():
    assert B.where("a", ["a"], []) == "確実" and B.where("b", ["a"], ["b"]) == "入り得る" and B.where("c", [], []) == "無し"
    rows = {"01": "あかい はこ", "02": "はこ を あけた", "03": "しろい いぬ", "04": "くろい ねこ"}
    s = {"順": ["01", "02", "03", "04"], "版": {"元": rows, "別": dict(rows, **{"03": "しろい はこ"})},
         "問い": {"一": {"文": "はこ を あけた", "見る行": ["02", "03"]}}}
    r = B.run(s)
    for v in r.values():
        for col in B.SEARCHERS:
            x = v["一"][col]
            assert len(x["確実に入る行"]) <= B.BUDGET and set(x["根拠の行"]) == {"02", "03"}
            assert x["確実に入る行"] == sorted(x["確実に入る行"]) and x["入り得る行"] == sorted(x["入り得る行"])


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_似て非なる答えの対（#271）"]
    assert len(N["札"]) == 8
    for v in N["結果"]["版"].values():
        for col in B.SEARCHERS:
            assert v["目的"][col]["確実に入る行"] == ["03", "05", "09"] and v["結果"][col]["確実に入る行"] == ["01", "02", "04"]
            assert v["目的"][col]["入り得る行"] == [] and v["結果"][col]["入り得る行"] == []
            assert v["目的"][col]["根拠の行"]["05"] == "確実" and v["結果"][col]["根拠の行"]["06"] == "無し"
