"""絞った行の読み直しの模擬の形のテスト（450 節の道具を手で置いた語の並びで流し、その出力を読み直す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_station_reread_run as T  # noqa: E402
import kotoyui_station_run as ST  # noqa: E402
from test_kotoyui_station import parse  # noqa: E402


def test_reread_fixes_with_other_reading():
    lines = ["4日目、xをCから鞄へ移した。", "雨", "23日目、xを鞄からEへ移した。"]
    check = {"物": "物A", "対象": [dict(行=1, 日=4, 物="物A", 元="場所C", 先="鞄"), dict(行=3, 日=23, 物="物A", 元="鞄", 先="入れ物E")],
             "予定否定": [], "問い": [dict(組="元の5問", 日=30, 答え="入れ物E", 根拠の行=3), dict(組="元の5問", 日=6, 答え="鞄", 根拠の行=1)]}
    mask = {"x": "物A", "C": "場所C", "E": "入れ物E"}
    result = ST.run(lines, check, mask, parse)
    # 既定の 3 行目の読みを保留に壊し、診断の読みは残す（読み直しで直るか）
    for x in result["読み方"]["既定"]["行"]:
        if x["行"] == 3:
            x["読み"] = dict(x["読み"], 日=None)
            x["表"] = dict(結果="保留", 足りない=["日"])
    for q in result["読み方"]["既定"]["問い"]:
        if q["日"] == 30:
            q["得た"], q["根拠の行"] = "鞄", [1]
    q30 = [q for q in result["読み方"]["既定"]["問い"] if q["日"] == 30][0]
    q30["関わる不足_全部"] = len(T.TL.cands(result["読み方"]["既定"]["行"], q30, {x["行"]: x["読み"].get("日") for x in result["読み方"]["既定"]["行"]}))
    res = T.run(result, lines, check, mask)
    y = res["読み方"]["既定"]
    assert y["照合_組み直しが450節と同じ"]
    for sel in ("字の一致の後", "欄の欠けだけ"):
        n = y["選び方"][sel]["数え"]["元の5問"]
        assert n["直った"] == 1 and n["壊れた"] == 0 and n["差し替えた行"] >= 1
    assert y["選び方"]["欄の欠けだけ"]["数え"]["元の5問"]["読み直した行"] > y["選び方"]["字の一致の後"]["数え"]["元の5問"]["読み直した行"]
