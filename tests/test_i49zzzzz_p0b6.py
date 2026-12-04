"""I49zzzzz P0-B の続き（掲示板 #220、固定点 #221: 役を外から渡した時、貸し手を保存して取り出せるか）の確かめ。

位相は登録の順番だけで決まる（文字の中身は使わない）ので、自分で付けた名前でも同じ数に成る。小例の文はリポジトリに無い。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b6 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_役を外から渡した上限確認（#220）"]["結果"]
M = B.measure({"三つ組": {"版1": ["甲", "箱", "渡す"], "版2": ["乙", "箱", "渡す"]}, "候補": ["甲", "乙"]})
C, G = B.FORMS


def test_same_numbers_whatever_the_names():
    assert M == N          # 文字の中身は使わない


def test_once_counted_role_store():
    assert M["まとめ"][C] == M["まとめ"][G] == dict(正答=2, 同点=0, 両方向で切り替わった=True)
    assert [M["版ごと"][C][v]["登録の後の点"] for v in ("版1", "版2")] == [[1.0, 0.0], [0.0, 1.0]]
    assert all(max(abs(x) for x in M["版ごと"][G][v]["登録の前の点"]) < 0.01 and M["版ごと"][G][v]["learn_を呼んだ回数"] == 2 for v in ("版1", "版2"))


def test_two_lenders_in_one_memory_is_not_scored():
    assert M["同じ記憶に二件"][C]["同点"] and M["同じ記憶に二件"][C]["点"] == [1.0, 1.0]
    g = M["同じ記憶に二件"][G]
    assert g["回した回数"] == g["外れが出た回数"] == B.LIMIT and abs(g["差"]) < 0.2
