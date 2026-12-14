"""時点で読むか薄れで読むか（386 節の道具）の小さな確かめ。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_decay_or_time_run as T  # noqa: E402

N = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄")


def test_records_keep_event_day_when_order_reversed():
    a, b = T.records(N, "正順"), T.records(N, "逆順")
    assert [(p, d) for _, p, d, _ in a] == [("入れ物A", 1), ("鞄", 2)]
    assert [(p, d) for _, p, d, _ in b] == [("鞄", 2), ("入れ物A", 1)]
    assert [k for *_, k in b] == [1, 2]


def test_no_decay_is_a_tie_and_held():
    r = T.table_read(T.records(N, "正順"), float("inf"), ["入れ物A", "鞄"], "物A")
    assert r["同点"] and r["答え"] is None


def test_event_day_wave_splits_the_days():
    res = T.run(N)
    for order in ("正順", "逆順"):
        m = res["順"][order]["方式"]["時点・出来事の日"]
        assert [m[q]["答え"] for q in ("現在", "一日目", "二日目")] == ["鞄", "入れ物A", "鞄"]


def test_deterministic():
    assert T.run(N) == T.run(N)


def test_last_before_control():
    recs = T.records(N, "逆順", "二")
    assert [T.last_before(recs, d) for d in (0, 4, 6, 10)] == [None, "入れ物A", "鞄", "鞄"]


def test_direction_sign_in_case_two():
    """虚部の符号: 問いの日より前の記録は負、後の記録は正（この例の範囲で）。"""
    res = T.run(N, "二")["順"]["正順"]["方式"]["時点・出来事の日"]
    assert res["4日目"]["向き"]["入れ物A"] < 0 < res["4日目"]["向き"]["鞄"]
    assert all(v > 0 for v in res["0日目"]["向き"].values())
    assert all(v < 0 for v in res["10日目"]["向き"].values())


def test_case_three_records_and_control():
    recs = T.records(N, "逆順", "三")
    assert [(p, d) for _, p, d, _ in recs] == [("入れ物A", 12), ("鞄", 6), ("入れ物A", 1)]
    assert [T.last_before(recs, d) for d in (0, 4, 6, 10, 12, 30)] == [None, "入れ物A", "鞄", "鞄", "入れ物A", "入れ物A"]
    r = T.run(N, "三")["順"]["正順"]["方式"]
    assert r["対照・時点順"]["4日目"]["根拠の日"] == 1 and r["対照・時点順"]["30日目"]["根拠の日"] == 12
    assert r["時点・出来事の日"]["4日目"]["根拠の日"] == "未測定"


def test_parts_add_up_and_mixed_order():
    r = T.run(N, "三")["順"]
    assert [d for _, _, d, _ in T.records(N, "混ぜ順", "三")] == [6, 1, 12]
    z = r["正順"]["方式"]["時点・出来事の日"]["6日目"]["寄与"]
    assert len(z["記録ごと"]) == 3 and all(abs(v) < 1e-5 for v in z["全部の時との差"].values())
