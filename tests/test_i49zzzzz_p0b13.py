"""I49zzzzz P0-B の続き（掲示板 #249・#250、固定点 #251: 名詞の版と「それ」の版で根拠を拾う）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b13 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_名詞の版とそれの版で根拠を拾う（#249）"]["結果"]


def _scene():
    rows = ["庭には古い鉢が並んでいた。", "朝のうちに風が止んだ。", "甲は縄を巻き、乙が杭を抜いた。", "荷車の上に板を積んだ。", "門の前に馬が待っていた。", "乙は木箱の錠を掛けた。",
            "土間に二つの桶が残っていた。", "青い桶は丙の持ち物だった。", "@@", "乙が荷車を引いた。", "坂の下で一度休んだ。", "丙が石をどけた。", "板は割れずに届いた。",
            "木箱は蔵に置いた。", "馬が出ると静かになった。", "門には轍だけが残った。"]
    mk = lambda t: {f"{i + 1:02d}": (t if r == "@@" else r) for i, r in enumerate(rows)}  # noqa: E731
    return dict(版={"名詞": mk("甲は青い桶を背負った。"), "それ": mk("甲はそれを背負った。")},
                問い={"二行": dict(文="甲が背負った物は誰の持ち物？", 根拠=["08", "09"]), "一行": dict(文="木箱の錠を掛けたのは誰？", 根拠=["06"])})


def test_mechanics_with_own_scene():
    m = B.measure(_scene())
    assert m["版で違う行"] == ["09"]
    for q in m["問い"].values():
        for v in q["版"].values():
            for col in B.SEARCHERS:
                x = v[col]
                assert x["失敗の段"] in ("第 1 回", "第 2 回", "無し")
                assert (x["失敗の段"] == "無し") == x["二段"]["根拠が全部そろった"]
                for p, r in x["第1回"]["根拠の順位の範囲"].items():
                    assert r[0] <= r[1] and r[0] == x["第1回"]["順位"][p]


def test_range_and_stage():
    assert B._range({"a": 2.0, "b": 2.0, "c": 3.0}, "a") == [2, 3]
    x = dict(第1回=dict(首位=["z"]), 二段=dict(根拠が全部そろった=False))
    assert B._stage(x, ["a"]) == "第 1 回"
    x = dict(第1回=dict(首位=["a"]), 二段=dict(根拠が全部そろった=False))
    assert B._stage(x, ["a", "b"]) == "第 2 回"


def test_once_counted_numbers():
    assert N["版で違う行"] == ["06"]
    a, b = N["問い"]["二行"]["版"], N["問い"]["一行"]["版"]
    for vn in a:
        for col in B.SEARCHERS:
            x = a[vn][col]
            assert x["第1回"]["首位"] == ["06"] and x["第2回"][0]["首位"] == ["08"] and x["失敗の段"] == "第 2 回"
            assert x["元の問いの上位2行"]["返した行"] == ["06", "08"]
            y = b[vn][col]
            assert y["第1回"]["首位"] == ["03"] and y["二段"]["返した行"] == ["03", "10"] and y["二段"]["余分な行"] == ["10"]
    s, g = B.SEARCHERS
    assert a["名詞の版"][s]["第2回"][0]["根拠の順位の範囲"]["05"] == [5, 5] and a["それの版"][s]["第2回"][0]["根拠の順位の範囲"]["05"] == [15, 15]
    assert a["名詞の版"][g]["第2回"][0]["根拠の順位の範囲"]["05"] == [3, 3] and a["それの版"][g]["第2回"][0]["根拠の順位の範囲"]["05"] == [10, 15]
