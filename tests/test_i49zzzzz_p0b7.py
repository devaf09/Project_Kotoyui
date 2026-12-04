"""I49zzzzz P0-B の続き（掲示板 #223、固定点 #224: 人名の位置が変わっても貸し手を同定できるか）の確かめ。

評価専用の 4 文はリポジトリに無いので、同じ形（貸し手 2 通り × 語順 2 通り）を自分の名前で作って確かめ、一度だけ数えた数と比べる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b7 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_人名の位置と貸し手（#223）"]["結果"]
M = B.measure({"候補": ["甲", "乙"], "何を": "箱", "どうする": "渡す",
               "文": {"A": ["甲が乙に箱を渡した。", "甲"], "B": ["乙に甲が箱を渡した。", "甲"], "C": ["乙が甲に箱を渡した。", "乙"], "D": ["甲に乙が箱を渡した。", "乙"]}})
FIRST, GIVEN = B.COLS


def test_same_shape_gives_the_once_counted_numbers():
    assert M == N


def test_first_seen_follows_word_order_not_roles():
    assert M["まとめ"][FIRST] == dict(正答=2, 同点=0, 文の数=4)
    assert [M["文ごと"][k][FIRST]["区分"] for k in "ABCD"] == ["正答", "誤答", "正答", "誤答"]
    assert not any(M["対"][FIRST]["語順だけ替えて答えが保たれた"].values()) and not any(M["対"][FIRST]["助詞を交換して答えが切り替わった"].values())


def test_given_subject_is_only_a_ceiling_check():
    assert M["まとめ"][GIVEN]["正答"] == 4 and all(M["対"][GIVEN]["語順だけ替えて答えが保たれた"].values()) and all(M["対"][GIVEN]["助詞を交換して答えが切り替わった"].values())
    assert M["既存の部品_本文から"].startswith("未評価")
