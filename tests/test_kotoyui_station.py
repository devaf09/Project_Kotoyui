"""200 行の崩れ方の読み出しの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_station_run as T  # noqa: E402
from test_kotoyui_date_form_variants import toks_for  # noqa: E402


def parse(s):
    if s.startswith("雨"):
        return [(1, "雨", "NOUN", 2, "nsubj", "雨"), (2, "降る", "VERB", 0, "ROOT", "降っ"), (3, "た", "AUX", 2, "aux", "た")]
    if s.startswith("予定"):
        t = toks_for(s[2:])
        return [x for x in t if x[1] != "た"]
    if "yを" in s:
        return [(a, "y" if b == "x" else b, c, d, e, "y" if f == "x" else f) for a, b, c, d, e, f in toks_for(s.replace("yを", "xを"))]
    return toks_for(s)


def test_counts_shape():
    lines = ["4日目、xをCから鞄へ移した。", "雨", "予定9日目、xを鞄からCへ移した。", "18日目、yをCから鞄へ移した。", "23日目、xを鞄からEへ移した。"]
    check = {"物": "物A", "対象": [dict(行=1, 日=4, 物="物A", 元="場所C", 先="鞄"), dict(行=5, 日=23, 物="物A", 元="鞄", 先="入れ物E")],
             "予定否定": [dict(行=3, 種類="予定")],
             "問い": [dict(組="元の5問", 日=0, 答え="不明", 根拠の行=None), dict(組="元の5問", 日=6, 答え="鞄", 根拠の行=1),
                     dict(組="補助", 日=30, 答え="入れ物E", 根拠の行=5)]}
    mask = {"x": "物A", "y": "物B", "C": "場所C", "E": "入れ物E"}
    res = T.run(lines, check, mask, parse)
    y = res["読み方"]["既定"]
    assert y["全行"]["行"] == 5 and y["全行"]["表に入った"] == 3 and y["全行"]["物Aの記録"] == 2 and y["全行"]["対象の外で物A"] == 0
    assert y["対象"]["表に入った"] == 2 and y["対象"]["誤登録"] == 0 and y["対象"]["物"]["合う"] == 2
    assert y["予定否定"]["表に入った"] == 0
    assert y["問いの数え"]["元の5問"] == dict(問い=2, 場所が合う=2, 根拠まで合う=2, 適切な不明=1, 最後の確認=0, 不要な最後の確認=0)
    assert y["問いの数え"]["補助"]["根拠まで合う"] == 1
    q = y["問い"][-1]
    assert q["関わる不足_物Aでない行を除く"] == 0 and q["関わる不足_全部"] >= 1  # 雨の行（物の欠け、日不明）
