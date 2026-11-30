"""I49zzzt 段 3: 木で引く（作り物の本で確かめる）。"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzt_books as B  # noqa: E402
import i49zzzt_tree as T  # noqa: E402

KANJI = "山川森林海空星月雪花風雲雨石岩砂島港橋塔門庭池泉谷峰畑村町城寺"


def _rows(n_books=3, chapters=4, per=6):
    """章ごとに、他の章に出ない語（章の語）を 1 つ、行ごとに、他の行に出ない語を 1 つ持つ作り物。"""
    rows = []
    for b in range(n_books):
        k = 0
        for c in range(chapters):
            cw = KANJI[b * chapters + c] + KANJI[(b * chapters + c + 13) % len(KANJI)] + "寺院"[c % 2]
            for i in range(per):
                j = b * 100 + c * 10 + i
                lw = "".join(chr(ord("ァ") + 2 * ((j * m) % 40) + 1) for m in (7, 11, 13)) + chr(ord("ァ") + 1 + 2 * (j % 40))
                rows.append((f"{b:06d}", c, k, f"{cw}の{lw}を見た。"))
                k += 1
    return rows


def test_layout_and_nodes_add_up():
    rows = _rows()
    t = T.Tree(rows, "行の鍵の和", 512)
    assert len(t.books) == 3 and len(t.chaps) == 12 and t.row_chap[-1] == 11 and t.chap_book.tolist() == [0] * 4 + [1] * 4 + [2] * 4
    assert np.allclose(t.c[0], t.leaf.k[:6].sum(0), atol=1e-4) and np.allclose(t.b[1], t.c[4:8].sum(0), atol=1e-3)
    g = T.Tree(rows, "2 つ組の波の和", 512)
    assert np.allclose(g.c[0], sum(T.gram_sum(r[3], 512) for r in rows[:6]), atol=1e-3)
    n = T.Tree(rows, "数え")
    assert sum(n.b[0].values()) == sum(sum(B.grams(r[3]).values()) for r in rows[:24])


def test_route_finds_chapter_and_shift_is_chance():
    rows = _rows()
    qs = B.make_queries(rows, 30)
    for kind in T.KINDS:
        t = T.Tree(rows, kind, 2048)
        r = T.route(t, rows, qs)
        z = T.route(t, rows, qs, shift=7)
        assert r["全体"]["章が四位以内"] >= 0.9, (kind, r["全体"])
        assert z["全体"]["章が一位"] <= 0.5 and z["全体"]["章が一位"] < r["全体"]["章が一位"], (kind, z["全体"])


def test_descent_full_beam_equals_flat_and_counts_work():
    rows = _rows()
    qs = B.make_queries(rows, 30)
    t = T.Tree(rows, "行の鍵の和", 1024)
    flat = B.evaluate(t.leaf, rows, qs)
    full = B.evaluate(T.Descent(t, 3, 12), rows, qs)
    assert full["全体"] == flat["全体"]
    d = T.Descent(t, 1, 2)
    part = B.evaluate(d, rows, qs)
    assert part["保存量"]["一問あたりの比べた数"] == 3 + 4 + 12
    assert part["全体"]["十位以内"] <= full["全体"]["十位以内"] + 1e-9
    sc = d.scores(qs[0]["問い"])
    assert int((sc > -2).sum()) == 12


def test_run_tool_shapes():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import i49zzzt_tree_run as R
    res = R.run(_rows(), 30, (512,), ((1, 1), (3, 12)), n_examples=4)
    assert len(res["道案内"]) == 3 * 2 and len(res["降りて引く"]) == 3 * 3 and len(res["例"]) == 4
    full = [r for r in res["降りて引く"] if r["幅"] == "本 3・章 12"]
    flat = [r for r in res["降りて引く"] if r["幅"].startswith("平ら")]
    assert [r["全体"] for r in full] == [r["全体"] for r in flat]
    assert len({e["問いの番号"] for e in res["例"]}) == 4 and all(len(e["順位"]) == 3 for e in res["例"])


def test_blocks_and_wave_leaf():
    rows = _rows(2, 4, 6)
    br = T.block_rows(rows, 4)
    assert [r[1] for r in br[:9]] == [0, 0, 0, 0, 1, 1, 1, 1, 2] and [r[2:] for r in br] == [r[2:] for r in rows]
    t = T.Tree(br, "2 つ組の波の和", 512)
    assert len(t.chaps) == 12 and np.bincount(t.row_chap).max() == 4
    assert T.block_size(rows, 1024) == int(256 / np.mean([len(r[3]) - 1 for r in rows])) and T.block_size(rows, 4) == 1
    m = T.Tree(rows, "数え", 512, wave_leaf=True)
    qs = B.make_queries(rows, 20)
    assert isinstance(m.leaf, B.FlatWaves) and T.route(m, rows, qs)["全体"] == T.route(T.Tree(rows, "数え"), rows, qs)["全体"]
    assert B.evaluate(T.Descent(m, 2, 8), rows, qs)["全体"] == B.evaluate(m.leaf, rows, qs)["全体"]


def test_run_blocks_shapes():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import i49zzzt_tree_run as R
    res = R.run_blocks(_rows(), 30, (256,), (12, 24))
    assert len(res["束"]) == 3 and all(len(x["降りて引く"]) == 2 and x["束の行の数"] >= 1 for x in res["束"])
    assert res["束"][0]["道案内"]["章が四位以内"] >= 0.9
    assert len(res["束"][0]["例"]) == 8 and R.golden(300, 8) == [185, 70, 256, 141, 27, 212, 97, 283]
    assert len(res["節は数えで葉は波"]) == 1 and len(res["節は数えで葉は波"][0]["降りて引く"]) == 3


def test_run_shares_shapes():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import i49zzzt_tree_run as R
    res = R.run_shares(_rows(), 30, 256, (0.25, 1.0), (12,))
    assert len(res["束"]) == 4 and res["束"][0]["束の行の数"] < res["束"][2]["束の行の数"]
    assert res["束"][0]["節"] == "木・数え（葉は波）" and all(len(x["例"]) == 8 and len(x["降りて引く"]) == 1 for x in res["束"])
