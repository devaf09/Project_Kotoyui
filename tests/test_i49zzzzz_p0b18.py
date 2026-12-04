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
