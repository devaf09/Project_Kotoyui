"""I49zzzzz P0-B の続き（掲示板 #268: 問いの言い換えの小さな対照）の確かめ。文はリポジトリに無いので、仕組みは小さい場面で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b18 as B  # noqa: E402


def test_keep():
    sc = {"a": 3.0, "b": 2.0, "c": 1.0, "d": 1.0, "e": 0.0}
    assert B.keep(sc, "b", 2) == "必ず残る" and B.keep(sc, "c", 3) == "同点処理しだい" and B.keep(sc, "e", 4) == "入らない"


def test_run_shape():
    s = {"行": {"01": "あかい はこ", "02": "はこ を あけた", "03": "しろい いぬ"}, "版": {"A": ["01", "02", "03"]}}
    r = B.run(s, {"元": "はこ を あけた", "短": "あけた"}, watch=("02", "03"))
    for x in r.values():
        for col in B.SEARCHERS:
            assert set(x[col]["行"]) == {"02", "03"} and x[col]["予算"] in (3, 5)


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_問いの言い換えの小さな対照（#268）"]["結果"]["結果"]
    s, g = B.SEARCHERS
    for q in ("元", "言い換え"):
        assert N[q][s]["首位"] == ["05"] and N[q][g]["首位"] == ["03", "05"] and not N[q][g]["単独首位"]
        assert N[q][s]["行"]["06"]["予算で"] == "必ず残る"
    assert N["元"][g]["行"]["06"] == dict(点=1.0, 順位の範囲=[3, 3], 予算で="必ず残る")
    assert N["言い換え"][g]["行"]["06"] == dict(点=0.0, 順位の範囲=[3, 10], 予算で="同点処理しだい")
