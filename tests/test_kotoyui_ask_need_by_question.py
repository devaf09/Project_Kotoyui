"""質問ごとの確認の要否の診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_need_by_question_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.LATERS) == 4 and len(T.ASKS) == 2 and len(T.WANT) == 8


def test_decide_three_ways():
    same = dict(中心の語="同じ", 付く語="同じ", 時の句="同じ", 時刻の語="同じ", 日="同じ", 先="同じ")
    assert T.decide("先", same) == dict(甲=False, 乙=False, 丙=False)
    assert T.decide("先", dict(same, 先="違う")) == dict(甲=True, 乙=True, 丙=True)
    assert T.decide("先", dict(same, 先="違う", 時の句="違う")) == dict(甲=True, 乙=True, 丙=False)
    assert T.decide(None, dict(same, 先="違う")) == dict(甲=True, 乙=False, 丙=False)


def test_by_question_on_hand_made_fragments():
    q = dict(中心の語="x", 付く語=["m"], 時の句=["3日のa"])
    a = dict(q, 先="k1")
    b = dict(q, 先="k2")
    c = dict(q, 時の句=["3日のb"], 先="k2")
    assert T.by_question("先", q, {"S-1": a, "S-2": b})["確認"] is True
    r = T.by_question("先", q, {"S-1": a, "S-2": c})
    assert r["問いの相手"] == ["S-1"] and r["確認"] is False
    assert T.by_question(None, q, {"S-1": a, "S-2": b})["確認"] is False
    assert "未測定" in T.by_question("先", dict(中心の語=None), {})


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["組"]) == set(T.LATERS) and set(r["数え"]) == set(T.ASKS)
    assert len(T.lines_of(r)) >= 5
