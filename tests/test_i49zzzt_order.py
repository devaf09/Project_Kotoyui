"""I49zzzt 段 4: 語の順を区別する結び方（作り物の行で確かめる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzt_order as O  # noqa: E402

W = ["学校", "図書館", "裏山", "灯台", "手紙", "汽車", "台所", "朝顔"]


def _rows():
    rows, k = [], 0
    for i in range(len(W)):
        a, b, c = W[i], W[(i + 1) % len(W)], W[(i + 3) % len(W)]
        for text in (f"{a}から{b}へ歩いて、{c}を見た。", f"{b}から{a}へ戻って、{c}を見た。", f"{c}の話をして、{a}に寄り、それから{b}へ行った。"):
            rows.append(("x", 0, k, text))
            k += 1
    return rows


def test_queries_come_in_both_directions():
    rows = _rows()
    qs = O.order_queries(rows)
    assert len(qs) % 2 == 0 and len(qs) >= 16
    for q in qs:
        assert q["正解"] and q["罠"] and not (q["正解"] & q["罠"])
    assert len(O.order_queries(rows, adjacent=False)) >= len(qs)


def test_binding_tells_order_and_attributes_do_not():
    rows = _rows()
    qs = O.order_queries(rows)
    a = O.order_eval(O.OrderIndex(rows, 1024, "属性だけ"), qs)
    b = O.order_eval(O.OrderIndex(rows, 1024, "隣の組"), qs)
    assert b["正解が罠より上の割合"] >= 0.95 and b["一位が正解"] >= 0.95 and b["一位が罠"] == 0.0
    assert 0.2 <= a["正解が罠より上の割合"] <= 0.8


def test_far_pairs_need_all_pairs():
    rows = [("x", 0, 0, "学校を出て、裏山を越え、図書館に着いた。"), ("x", 0, 1, "図書館を出て、裏山を越え、学校に着いた。"), ("x", 0, 2, "灯台と手紙と汽車の話。")]
    qs = O.order_queries(rows, adjacent=False)
    far = [q for q in qs if set(q["問い"]) == {"学校", "図書館"}]
    assert len(far) == 2
    near = O.order_eval(O.OrderIndex(rows, 1024, "隣の組"), far)
    full = O.order_eval(O.OrderIndex(rows, 1024, "行の中の全部の組"), far)
    assert full["正解が罠より上の割合"] == 1.0 and near["正解が罠より上の割合"] < 1.0


def test_run_order_shapes():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import i49zzzt_tree_run as R
    res = R.run_order(_rows(), (512,))
    for one in res.values():
        assert len(one["結果"]) == 3 and len(one["例"]) == 8 and all(len(e["正解が罠より上の割合"]) == 3 for e in one["例"])
