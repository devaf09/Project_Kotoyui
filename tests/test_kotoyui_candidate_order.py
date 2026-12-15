"""再確認の候補の選び方の比べの形のテスト（解析は通さず、手で置いた語の並びを返す）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import i49_place_ledger as PL  # noqa: E402
import kotoyui_candidate_order_run as T  # noqa: E402


def ledger():
    L = PL.PlaceLedger()
    L.record("v-1", "物A", "鞄", 18, "v-1")
    return L


SHORT = [dict(行=3, 日=23, 足りない=["先"], 物が欠けた=False), dict(行=6, 日=30, 足りない=["物"], 物が欠けた=True),
         dict(行=9, 日=None, 足りない=["日"], 物が欠けた=False)]


def test_orders_and_unknown_days():
    L = ledger()
    assert T.choose(L, SHORT, 35, "行順", "候補に含む")["候補の行"] == [3]
    assert T.choose(L, SHORT, 35, "行順", "候補に含む", reverse=True)["候補の行"] == [9]
    assert T.choose(L, SHORT, 35, "最新順", "候補に含む")["候補の行"] == [6]
    assert T.choose(L, SHORT, 35, "最新順", "候補に含む", reverse=True)["候補の行"] == [6]
    r = T.choose(L, SHORT, 20, "最新順", "存在だけ添える")
    assert r["候補の行"] == [] and r["形"] == "回答" and r["日の分からない記録が在る"]
    r = T.choose(L, SHORT, 20, "最新順", "候補に含む")
    assert r["候補の行"] == [9] and r["形"] == "最後の確認"
    two = SHORT + [dict(行=10, 日=None, 足りない=["日"], 物が欠けた=False)]
    assert T.choose(L, two, 20, "最新順", "候補に含む")["候補の行"] == [9, 10]  # 日不明は同じ順位
