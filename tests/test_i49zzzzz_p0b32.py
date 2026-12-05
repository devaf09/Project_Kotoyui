"""I49zzzzz P0-B の続き（掲示板 #346: 呼び掛けの位置だけを替えた 2 版）の確かめ。文はリポジトリに無いので、自分で作った会話で確かめる。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b32 as B  # noqa: E402

MAT = dict(候補=["草取り", "棚拭き"], 照会対象="棚拭き",
           版={"前": "甲子：乙彦、草取りはどこまで進んだか教えて。／甲子：それと棚拭きも知りたい。／乙彦：雑巾を絞って二段目まで来ています。",
               "後": "甲子：草取りはどこまで進んだか教えて。／甲子：それと乙彦、棚拭きも知りたい。／乙彦：雑巾を絞って二段目まで来ています。"})


def test_call_position_moves_choice():
    m = B.measure(MAT)
    a, b = m["版"]["前"], m["版"]["後"]
    assert a["位置"]["最終発話の話し手の印が出る発話"] == [1] and b["位置"]["最終発話の話し手の印が出る発話"] == [2]
    for name in B.BOARDS:
        assert a["板"][name]["絞り"] == "宛先" and a["板"][name]["選んだ名前"] == "草取り"
        assert b["板"][name]["絞り"] == "宛先" and b["板"][name]["選んだ名前"] == "棚拭き"
        assert len(a["板"][name]["絞る前の残り"]) == 2


def test_no_label_no_narrowing():
    h = "甲子：草取りはどこまで進んだか教えて。／甲子：それと棚拭きも知りたい。／乙彦：雑巾を絞って二段目まで来ています。"
    r = B.read_one(h, ["草取り", "棚拭き"])
    assert r["板"][B.W.BOARD]["絞り"] == "無し" and r["板"][B.W.BOARD]["選んだ名前"] == "棚拭き"
    assert r["板"][B.W.BOARD_HOLD]["選んだ名前"] == "特定不能"
