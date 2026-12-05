"""I49zzzzz P0-B の続き（掲示板 #303・#306: 持ち主の行だけを替えた 3 版）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめる。
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b24 as B  # noqa: E402

ROWS = ["庭には古い鉢が並んでいた。", "朝のうちに風が止んだ。", "甲は縄を巻き、乙が杭を抜いた。", "荷車の上に板を積んだ。", "門の前に馬が待っていた。", "乙は木箱の錠を掛けた。",
        "土間に二つの桶が残っていた。", "青い桶は丙の持ち物で、赤い桶は寺の物だった。", "甲は青い桶を背負い、赤い桶を蔵へ戻した。", "乙が荷車を引いた。", "坂の下で一度休んだ。",
        "丙が石をどけた。", "板は割れずに届いた。", "木箱は蔵に置いた。", "馬が出ると静かになった。", "門には轍だけが残った。"]
SCENE = dict(行={f"{i + 1:02d}": r for i, r in enumerate(ROWS)}, 問い=dict(文="甲が背負った桶は誰の持ち物？"),
             版=dict(B="青い桶は寺の物で、赤い桶は丙の持ち物だった。", C="青い桶の持ち主は分からず、赤い桶は丙の持ち物だった。"),
             答えの名札=dict(A="持ち主を答える", B="前提を訂正する", C="証拠不足で保留"))


def test_only_owner_row_changes():
    a, b = dict(B.rows_of(SCENE, "A")), dict(B.rows_of(SCENE, "B"))
    assert [i for i in a if a[i] != b[i]] == ["08"]
    assert dict(B.rows_of(SCENE, "C"))["08"] == SCENE["版"]["C"]


def test_human_rule_is_fixed_and_mechanical():
    n = SCENE["答えの名札"]
    assert B.human("B", ["08", "09"], n) == "前提を訂正する"
    assert B.human("A", ["09", "14"], n).startswith("保留")
    assert B.human("C", ["08", "14"], n).startswith("答えられない")


def test_measure_shape_and_no_answer_text():
    m = B.measure(SCENE)
    assert list(m["版"]) == ["A", "B", "C"] and m["版"]["A"]["変えた行"] == []
    for v in m["版"].values():
        for x in v["検索器"].values():
            assert x["二段"]["走査した行の数"] == 16 + 15 * len(x["第1回"]["首位"])
            for mode in B.MODES:
                assert x[mode]["ことゆいの答え"] == B.NOT_MEASURED


def test_once_counted_numbers():
    import json
    N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_持ち主の行だけを替えた3版（#303・#306）"]["結果"]
    S, G = B.SEARCHERS
    assert not N["返す行は3版で同じ"]
    for v in "ABC":
        for col in (S, G):
            x = N["版"][v]["検索器"][col]
            assert x["第1回"]["首位"] == ["09"] and x["第2回"][0]["首位"] == ["08"]
            assert x["二段"]["返した行"] == ["08", "09"]
    assert N["版"]["C"]["検索器"][S]["第1回"]["根拠の順位"]["08"] == 3
    assert N["版"]["C"]["検索器"][S]["元の問いの上位2行"]["返した行"] == ["09", "14"]
    assert N["版"]["C"]["検索器"][S]["元の問いの上位2行"]["人が答えられる事"].startswith("保留")
    assert N["版"]["C"]["検索器"][G]["元の問いの上位2行"]["返した行"] == ["08", "09"]
