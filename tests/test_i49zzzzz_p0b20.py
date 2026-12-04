"""I49zzzzz P0-B の続き（掲示板 #276: 類推に使える過去の事例の検索）の確かめ。文はリポジトリに無いので、仕組みは小さい場面で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b20 as B  # noqa: E402


def test_rank_cases_shape():
    s = {"未知の事例": {"元": "あかい はこ を あけた", "対": "しろい いぬ が ねた"}, "問い": "どうなる？",
         "過去の事例": {"甲": "あかい はこ を しめた", "乙": "しろい いぬ が はしった"}}
    r = B.run(s)
    for v in r.values():
        for col in B.SEARCHERS:
            x = v[col]
            assert set(x["事例"]) == {"甲", "乙"} and x["首位"] and all(1 <= y["順位の範囲"][0] <= 2 for y in x["事例"].values())
    g = B.SEARCHERS[1]
    assert r["元"][g]["首位"] == ["甲"] and r["対"][g]["首位"] == ["乙"]


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_類推に使える過去の事例の検索（#276）"]["結果"]["版"]
    for v in N.values():
        for col in B.SEARCHERS:
            assert v[col]["首位"] == ["乙"] and not v[col]["首位が同点"] and v[col]["事例"]["甲"]["順位の範囲"] == [2, 2]
    for col in B.SEARCHERS:
        gap = {v: N[v][col]["事例"]["乙"]["点"] - N[v][col]["事例"]["甲"]["点"] for v in N}
        assert gap["対照版"] > gap["元版"] > 0
