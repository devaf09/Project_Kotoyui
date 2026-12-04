"""I49zzzzz P0-B の続き（掲示板 #229、固定点 #230: 既存の木で、親を選んでから子を読み直す）の確かめ。

文はリポジトリに無いので、仕組みは自分で作った小さい資料で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b9 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_既存の木で親から子を読み直す（#229）"]["結果"]
COUNT, SUM = B.PARENTS


def test_mechanics_with_own_text():
    data = dict(T="朝いちばんに、甲は乙に青い箱を渡した。", N="昼には窓を開けて風を入れた。", C="次の朝に、丙は乙に青い箱を渡した。",
                問い={"問い1": "朝いちばんに青い箱を渡したのは誰？"}, 人名=["甲", "乙", "丙"], F=[f"{i} 番の札は白い札だった。" for i in range(300)])
    extra = {"問い3": "まるで関係の無いことば", "U": "甲は乙に青い箱を渡した。", "V": "丙は乙に青い箱を渡した。"}
    m = B.measure(data, extra)
    for v in m["条件"].values():
        assert v["葉と 148 節の S の点の最大絶対差"] < 1e-6
        for k in B.PARENTS:
            x = v[k]
            assert x["束の数"] == 38 and [x["残す束ごと"][str(b)]["比べた葉の数"] <= 8 * b for b in B.BEAMS] == [True] * 4
            assert all(y["正解の行の順位"] == "探索外" for y in x["残す束ごと"].values() if not y["正解の束が残った"])


def test_once_counted_descent_numbers():
    c = N["条件"]
    q1, q3, uv, vu = (c[k] for k in c)
    for kind in B.PARENTS:
        assert q1[kind]["親での正解の束の順位"] == 2 and [q1[kind]["残す束ごと"][k]["選んだ行"] for k in "1248"] == ["C", "T", "T", "T"]
        assert [uv[kind]["残す束ごと"][k]["選んだ行"] for k in "1248"] == ["V", "U", "U", "U"] and [vu[kind]["残す束ごと"][k]["選んだ行"] for k in "1248"] == ["U"] * 4
        assert vu[kind]["診断_正解の束を手で渡す"]["正解の行を選んだ"] and not q3[kind]["診断_正解の束を手で渡す"]["正解の行を選んだ"]
    assert q3[COUNT]["親の首位同点の数"] == 38 and all(q3[COUNT]["残す束ごと"][k]["境目の同点を入力順で決めた"] for k in "1248")
    assert q3[SUM]["親での正解の束の順位"] == 14 and not any(q3[SUM]["残す束ごと"][k]["正解の束が残った"] for k in "1248")
    assert all(v["葉と 148 節の S の点の最大絶対差"] < 1e-6 for v in c.values())
