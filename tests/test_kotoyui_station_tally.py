"""200 行の仮集計の形のテスト（450 節の道具を手で置いた語の並びで流し、その出力を読み直す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_station_run as ST  # noqa: E402
import kotoyui_station_tally_run as T  # noqa: E402
from test_kotoyui_station import parse  # noqa: E402


def test_tally_shape():
    lines = ["4日目、xをCから鞄へ移した。", "雨", "18日目、yをCから鞄へ移した。", "x", "23日目、xを鞄からEへ移した。"]
    check = {"物": "物A", "対象": [dict(行=1, 日=4, 物="物A", 元="場所C", 先="鞄"), dict(行=5, 日=23, 物="物A", 元="鞄", 先="入れ物E")],
             "予定否定": [],
             "問い": [dict(組="元の5問", 日=6, 答え="鞄", 根拠の行=1), dict(組="補助", 日=30, 答え="入れ物E", 根拠の行=5)]}
    mask = {"x": "物A", "y": "物B", "C": "場所C", "E": "入れ物E"}
    result = ST.run(lines, check, mask, lambda s: parse(s) if s != "x" else [(1, "x", "NOUN", 0, "ROOT", "x")])
    res = T.run(result, lines, check, mask)
    assert res["語の在る行"] == 3 and res["語の在る対象の外の行"] == [4]
    y = res["読み方"]["既定"]
    n = y["数え"]
    assert n["元の5問"]["照合が合わない問い"] == 0 and n["補助"]["照合が合わない問い"] == 0
    q6 = y["問い"][0]
    assert 2 in q6["候補_前"] and 4 in q6["候補_前"] and q6["候補_後"] == [4]   # 雨の行は一致で落ち、語だけの行は残る
    assert n["元の5問"]["正答にも付く_前"] == 1 and n["元の5問"]["正答にも付く_後"] == 1
    assert [o["行"] for o in y["対象の外"]] == [4] and ("元の5問", 6) in y["対象の外"][0]["残る問い"]
