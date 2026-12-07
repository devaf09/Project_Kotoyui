"""状況波あり／なし v0.1 の確かめ（手で書いた架空の行）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_situation200 as S  # noqa: E402

BASE = ["窓口で手続きをしている。", "受付の係員「青い札を三番の棚に置きます」", "別の人が割り込んだ。「赤い箱を運びます」"]
Q = "青い札はどこに置く？"


def test_three_lines_same_in_both_modes():
    it = dict(id="x", lines=BASE[:2] + ["客「お願いします」"], question=Q)
    a, b = S.decide(it, "なし"), S.decide(it, "あり")
    assert a["答え"] == b["答え"] == "青い札を三番の棚に置きます" and b["宛先"] == 2 and a["根拠の行"] == [2, 3]


def test_addressee_changes_only_with_situation():
    to_first = dict(id="p", lines=BASE + ["客は受付の係員の方を見た。「はい」"], question=Q)
    to_other = dict(id="q", lines=BASE + ["客は割り込んだ別の人に答えた。「はい」"], question=Q)
    for it in (to_first, to_other):
        assert S.decide(it, "なし")["状態"] == "確定"
    a, b = S.decide(to_first, "あり"), S.decide(to_other, "あり")
    assert a["宛先"] == 2 and a["状態"] == "確定"
    assert b["宛先"] == 3 and b["状態"] == "保留" and b["根拠の行"] == [3, 4]


def test_no_candidates_holds():
    r = S.decide(dict(id="z", lines=["地の文だけ。", "客「はい」"], question=Q), "あり")
    assert r["状態"] == "保留" and r["候補"] == []
