"""I49zzzzz P0-B の続き（掲示板 #367: 波が一致したら進み、割れたら尋ねる）の確かめ。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b36 as D  # noqa: E402


def clear(ID, a, b):
    return {"ID": ID, "欄": "意味に差の有る版", "従来": "当たり", "波・日誌ごと": {"採点": a}, "波・重ねた記憶": {"採点": b}}


def test_clear_and_both_recount():
    per = [clear("A", "当たり", "当たり"), clear("B", "誤対象", "誤対象"), clear("C", "当たり", "誤対象"),
           {"ID": "Z", "欄": "両方に通る版", "従来": "断定"}]
    m = D.recount_clear(per)
    assert m["会話"] == 3 and m["集計"] == {"直接正答": 1, "直接誤対象": 1, "確認": 1}
    both = D.recount_both([{"ID": "X", "波の答え": {"波・日誌ごと": "作業1", "波・重ねた記憶": "作業2"}},
                           {"ID": "Y", "波の答え": {"波・日誌ごと": "作業2", "波・重ねた記憶": "作業2"}}])
    assert both["集計"] == {"確認": 1, "断定": 1}
