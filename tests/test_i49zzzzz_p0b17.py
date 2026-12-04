"""I49zzzzz P0-B の続き（掲示板 #265: 操作と効果の間に一言を挟む）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい場面で確かめる。
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b17 as B  # noqa: E402


def test_record_and_order():
    r = B.record(["04", "05", "07"], ["05", "06"])
    assert r["行ごと"] == {"05": True, "06": False} and not r["根拠がそろう"] and r["余分な行"] == ["04", "07"] and r["返却数"] == 3
    rows = {"01": "あかい はこ", "02": "あおい はこ を あけた", "03": "しろい いぬ", "04": "くろい ねこ"}
    a = B.measure(rows, ["01", "02", "03", "04"], "はこ を あけた", ["02", "03"], "02")
    b = B.measure(rows, ["01", "02", "04", "03"], "はこ を あけた", ["02", "03"], "02")
    assert a["上限診断"]["取得集合"] == ["01", "02", "03"] and a["上限診断"]["根拠がそろう"]
    assert b["上限診断"]["取得集合"] == ["01", "02", "04"] and not b["上限診断"]["根拠がそろう"]
    for col in B.SEARCHERS:
        assert a["結果"][col]["起点"] == b["結果"][col]["起点"]
