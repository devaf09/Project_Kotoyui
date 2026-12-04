"""I49zzzzz P0-B の続き（掲示板 #246、固定点 #247: 最初の行から離れた根拠へ戻る二段の検索）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b12 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_最初の行から離れた根拠へ戻る（#246）"]["結果"]
S, G = B.SEARCHERS


def test_mechanics_with_own_scene():
    rows = ["庭には古い鉢が並んでいた。", "朝のうちに風が止んだ。", "甲は縄を巻き、乙が杭を抜いた。", "荷車の上に板を積んだ。", "門の前に馬が待っていた。", "乙は木箱の錠を掛けた。",
            "土間に二つの桶が残っていた。", "青い桶は丙の持ち物で、赤い桶は寺の物だった。", "甲は青い桶を背負い、赤い桶を蔵へ戻した。", "乙が荷車を引いた。", "坂の下で一度休んだ。",
            "丙が石をどけた。", "板は割れずに届いた。", "木箱は蔵に置いた。", "馬が出ると静かになった。", "門には轍だけが残った。"]
    scene = dict(行={f"{i + 1:02d}": r for i, r in enumerate(rows)},
                 問い={"二行": dict(文="甲が背負った桶は誰の持ち物？", 答え="丙", 根拠=["08", "09"]), "一行": dict(文="木箱の錠を掛けたのは誰？", 答え="乙", 根拠=["06"])})
    m = B.measure(scene)
    for q in m["問い"].values():
        assert q["二つの版で同じ結果"]
        for x in q["版"]["またぐ版"].values():
            first = x["第1回"]["首位"]
            assert x["二段"]["走査した行の数"] == 16 + 15 * len(first)
            assert all(s["問いにした行"] not in s["点"] for s in x["第2回"])
            assert set(first) <= set(x["二段"]["返した行"])
            assert x["二段"]["余分な行"] == [i for i in x["二段"]["返した行"] if i not in q["根拠"]]
    assert "\"首位と共有する連続2文字\"" not in json.dumps(m, ensure_ascii=False)


def test_top2_keeps_ties_at_the_edge():
    assert B._top2({"a": 3.0, "b": 2.0, "c": 2.0, "d": 1.0}) == ["a", "b", "c"]
    assert B._tops({"a": 1.0, "b": 1.0, "c": 0.0}) == ["a", "b"]


def test_once_counted_numbers():
    a, b = N["問い"]["二行"], N["問い"]["一行"]
    assert a["二つの版で同じ結果"] and b["二つの版で同じ結果"]
    for col in (S, G):
        x = a["版"]["またぐ版"][col]
        assert x["第1回"]["首位"] == ["09"] and x["第2回"][0]["首位"] == ["08"]
        assert x["二段"]["返した行"] == ["08", "09"] and x["元の問いの上位2行"]["返した行"] == ["08", "09"]
        assert x["二段"]["走査した行の数"] == 31 and x["元の問いの上位2行"]["走査した行の数"] == 16
        assert b["版"]["またぐ版"][col]["第1回"]["首位"] == ["06"]
    assert b["版"]["またぐ版"][S]["二段"]["余分な行"] == ["14"] and b["版"]["またぐ版"][G]["二段"]["余分な行"] == ["09", "14"]
    assert b["版"]["またぐ版"][G]["元の問いの上位2行"]["返した行の数"] == 4
