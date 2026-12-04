"""I49zzzzz P0-B の続き（掲示板 #239、固定点 #243: 自然な場面で 2 行の根拠を拾う）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b11 as B  # noqa: E402
import i49zzzzz_p0b9 as B9  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_自然な場面で2行の根拠を拾う（#239）"]["結果"]
COUNT, SUM = B9.PARENTS


def test_mechanics_with_own_scene():
    rows = ["庭には古い鉢が並んでいた。", "朝のうちに風が止んだ。", "甲は縄を巻き、乙が杭を抜いた。", "荷車の上に板を積んだ。", "門の前に馬が待っていた。", "乙は木箱の錠を掛けた。",
            "土間に二つの桶が残っていた。", "青い桶は丙の持ち物で、赤い桶は寺の物だった。", "甲は青い桶を背負い、赤い桶を蔵へ戻した。", "乙が荷車を引いた。", "坂の下で一度休んだ。",
            "丙が石をどけた。", "板は割れずに届いた。", "木箱は蔵に置いた。", "馬が出ると静かになった。", "門には轍だけが残った。"]
    scene = dict(行={f"{i + 1:02d}": r for i, r in enumerate(rows)},
                 問い={"二行": dict(文="甲が背負った桶は誰の持ち物？", 答え="丙", 根拠=["08", "09"]), "一行": dict(文="木箱の錠を掛けたのは誰？", 答え="乙", 根拠=["06"])})
    m = B.measure(scene)
    two = m["問い"]["二行"]["版"]
    assert two["またぐ版"][COUNT]["根拠の束"] == {"08": 0, "09": 1} and two["同じ束の版"][COUNT]["根拠の束"] == {"08": 0, "09": 0}
    assert two["同じ束の版"]["並び"][-1] == "01" and two["またぐ版"]["並び"][0] == "01"
    for q in m["問い"].values():
        for v in q["版"].values():
            for k in B9.PARENTS:
                x = v[k]
                assert x["残す束ごと"]["2"]["比べた葉の数"] == 16 and x["残す束ごと"]["2"]["そろうまでに読む行"] == x["平ら"]["そろうまでに読む行"]
                one = x["残す束ごと"]["1"]
                assert one["根拠が全部残った"] == (one["そろうまでに読む行"] != "そろわない") == (not one["探索外の根拠"])
    assert not any(two["またぐ版"][k]["残す束ごと"]["1"]["根拠が全部残った"] for k in B9.PARENTS)


def test_need_counts_ties_on_the_bad_side():
    r = B._need(["a", "b", "c", "d"], [0.5, 0.5, 0.9, 0.1], [True] * 4, ["a"])
    assert r["根拠の順位の範囲"] == {"a": [2, 3]} and r["そろうまでに読む行"] == 3
    r = B._need(["a", "b"], [0.5, 0.4], [False, True], ["a", "b"])
    assert r["そろうまでに読む行"] == "そろわない" and r["探索外の根拠"] == ["a"]


def test_once_counted_scene_numbers():
    two, one = N["問い"]["二行"]["版"], N["問い"]["一行"]["版"]
    for v in two.values():
        for k in B9.PARENTS:
            assert v[k]["平ら"]["首位の行"] == "09" and v[k]["平ら"]["そろうまでに読む行"] == 2 and v[k]["残す束ごと"]["2"]["そろうまでに読む行"] == 2
    for k in B9.PARENTS:
        assert two["またぐ版"][k]["残す束ごと"]["1"]["探索外の根拠"] == ["08"]
    assert two["同じ束の版"][COUNT]["残す束ごと"]["1"]["そろうまでに読む行"] == 2
    assert two["同じ束の版"][SUM]["残す束ごと"]["1"]["探索外の根拠"] == ["08", "09"] and two["同じ束の版"][SUM]["残す束ごと"]["1"]["首位の行"] == "14"
    for v in one.values():
        for k in B9.PARENTS:
            assert v[k]["平ら"]["首位の行"] == "06" and all(v[k]["残す束ごと"][b]["そろうまでに読む行"] == 1 for b in "12")
