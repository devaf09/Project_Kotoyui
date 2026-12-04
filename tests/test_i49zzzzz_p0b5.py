"""I49zzzzz P0-B の続き（掲示板 #217、固定点 #218: 行の検索が効く範囲の追試）の確かめ。

読み出し専用の文はリポジトリに無いので、仕組みは自分で作った小さい資料で確かめ、一度だけ数えた数は numbers の中身で確かめる。
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_p0b5 as B  # noqa: E402

N = json.load(open(os.path.join(ROOT, "docs", "numbers", "i49zzzzz_demo_log.json"), encoding="utf-8"))["P0-B_行の検索が効く範囲の追試（#217）"]["結果"]
A, U = B.COLS


def test_mechanics_with_own_text():
    data = dict(T="朝いちばんに、青い箱を棚の上に置いた。", N="昼には窓を開けて風を入れた。", C="夕方に、青い箱を机の上に置いた。",
                問い={"問い1": "青い箱を置いたのは誰？"}, 人名=["甲", "乙"], F=[f"{i} 番の札は白い札だった。" for i in range(300)])
    extra = {"問い3": "まるで関係の無いことば", "U": "甲は青い箱を置いた。", "V": "乙は青い箱を置いた。"}
    m = B.measure(data, extra)
    assert m["順の対"][f"{U}・まとめ"] == dict(二つの版で行ごとの点の最大絶対差=0.0, 両方向で単独正解=False)
    assert all(m["順の対"][o][U]["区分"] == "同点保留" for o in B.ORDERS)


def test_once_counted_numbers_hold_ids_only():
    for rival in ("競合無", "競合有"):
        q = N["問い3"][rival]
        assert q[U]["区分"] == "同点保留" and q[U]["首位の数"] == 302
        assert q[A]["区分"] == "誤選択" and q[A]["T_の順位"] > 200 and q[A]["首位"][0].startswith("F")
        assert q["共通の文字二つ組"]["無関係な行の最大"] == 0 and all(v == 0 for v in q["共通の文字二つ組"]["行ごとの数"].values())
    p = N["順の対"]
    assert [p[o][A]["区分"] for o in B.ORDERS] == ["単独正解", "誤選択"] and [p[o][A]["首位"] for o in B.ORDERS] == [["U"], ["U"]]
    assert all(p[o][U]["区分"] == "同点保留" and p[o][U]["首位の数"] == 2 for o in B.ORDERS)
    assert not p[f"{A}・まとめ"]["両方向で単独正解"] and p[f"{A}・まとめ"]["二つの版で行ごとの点の最大絶対差"] == 0.0
    assert abs(p[B.ORDERS[0]][A]["U_の点"] - p[B.ORDERS[0]][A]["V_の点"]) < 0.01
