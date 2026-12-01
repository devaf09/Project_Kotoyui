"""I49zzzu 段 2: 場面の鍵を直前の数行から作る（作り物の本で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzt_books as B  # noqa: E402
import i49zzzu_real as R  # noqa: E402
from test_i49zzzt_tree import _rows  # noqa: E402


def test_windows_stay_inside_chapter():
    rows = _rows(2, 3, 6)
    w = R.windows(rows, 3)
    assert 0 not in w and 2 not in w and w[3] == [0, 1, 2] and 6 not in w and w[9] == [6, 7, 8]
    assert all(rows[j][:2] == rows[i][:2] for i, js in w.items() for j in js)


def test_context_of_same_chapter_is_closer_when_chapters_share_words():
    rows = _rows(3, 4, 12)                     # 作り物は、章ごとに他に出ない語を全部の行が持つ
    s = R.context_sim(rows, 3, 1024, 40)
    assert s["同じ章の離れた所"]["波の近さの平均"] > s["別の本"]["波の近さの平均"] + 0.1
    assert s["同じ章と別の章を分けられる割合"]["波"] >= 0.9 and s["同じ章と別の章を分けられる割合"]["数え"] >= 0.9
    g = R.chapter_guess(rows, 3, 1024, 40)
    assert g["章を当てる_数えの節"] >= 0.9 and g["章を当てる_波の節"] >= 0.8 and g["当てずっぽう"] == round(1 / 12, 4)


def test_bound_search_orders_conditions():
    rows = _rows(3, 4, 12)
    qs = B.make_queries(rows, 40)
    r = R.bound_search(rows, qs, 3, 1024)
    res = r["結果"]
    assert r["使った問い"] > 10
    assert res["正解の章の中だけ（上の限り）"]["一位"] >= res["場面無し（平らな検索）"]["一位"]
    assert res["同じ行の場面の鍵（上の限り）"]["十位以内"] >= res["別の章の鍵"]["十位以内"]
    assert res["同じ章の離れた所の鍵"]["十位以内"] >= res["別の章の鍵"]["十位以内"]


def test_run_tool_shapes():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import i49zzzu_real_run as X
    res = X.run(_rows(3, 4, 12), (2, 3), 512, 30, 20)
    assert len(res["鍵どうしの近さ"]) == 2 and len(res["章を当てる"]) == 2 and len(res["結んで引く"]) == 2
    assert set(res["結んで引く"][0]["結果"]) >= {"場面無し（平らな検索）", "別の章の鍵"}


def test_auc_counts_ties_as_half():
    assert R._auc([3, 2], [1, 2]) == (2 + 1.5) / 4 and R._auc([1], [1]) == 0.5 and R._auc([5, 6], [1, 2, 3]) == 1.0
