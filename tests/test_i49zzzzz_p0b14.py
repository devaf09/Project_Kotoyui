"""I49zzzzz P0-B の続き（掲示板 #253、固定点 #254: 尋ね直して離れた根拠に届くか）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b14 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_尋ね直して離れた根拠に届くか（#253）"]["結果"]
S, G = B.SEARCHERS


def test_mechanics_with_own_scene():
    rows = ["庭には古い鉢が並んでいた。", "朝のうちに風が止んだ。", "甲は縄を巻き、乙が杭を抜いた。", "荷車の上に板を積んだ。", "門の前に馬が待っていた。", "乙は木箱の錠を掛けた。",
            "土間に青い桶が残っていた。", "青い桶の底には丙の名が有った。", "甲は青い桶を蔵の上の段に置いた。", "乙が荷車を引いた。", "坂の下で一度休んだ。", "丙が石をどけた。",
            "板は割れずに届いた。", "木箱は蔵に置いた。", "馬が出ると静かになった。", "門には轍だけが残った。"]
    r = {f"{i + 1:02d}": x for i, x in enumerate(rows)}
    m = B.measure(r, "蔵の上の段に置かれた物は誰の物？", ["08", "09"], {"a": None, "c": "青い桶"}, ["08", "07"])
    for x in m["結果"].values():
        first = x["第1回"]["首位"]
        for y in x["第2回"].values():
            assert y["走査した行の数"] == 16 + 15 * len(first)
            assert all(st["問いにした行を除いた"] not in st["点"] for st in y["段"])
            assert set(first) <= set(y["返した行"])
    assert m["結果"][G]["第2回"]["c"]["段"][0]["首位"] == ["07", "08"]


def test_once_counted_numbers():
    r = N["結果"]
    for col in (S, G):
        assert r[col]["第1回"]["首位"] == ["06"]
        assert r[col]["第2回"]["a"]["段"][0]["首位"] == ["08"] and not r[col]["第2回"]["a"]["根拠が全部そろった"]
    assert r[S]["第2回"]["b"]["段"][0]["首位"] == ["10"]
    assert len(r[G]["第2回"]["b"]["段"][0]["首位"]) == 15
    for q in "cd":
        assert r[S]["第2回"][q]["段"][0]["首位"] == ["04"] and r[S]["第2回"][q]["段"][0]["見る行の順位の範囲"]["05"] == [2, 2]
        assert r[G]["第2回"][q]["段"][0]["首位"] == ["04", "05"] and r[G]["第2回"][q]["返した行"] == ["04", "05", "06"]
