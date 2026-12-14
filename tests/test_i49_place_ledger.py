"""所在の記録の表 v0.1 の形のテスト（試験の例とは別の小さい例）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49_place_ledger as PL  # noqa: E402


def test_correct_marks_target_and_move_keeps_old():
    a = PL.PlaceLedger()
    a.record("r1", "x", "p", 5, "s1")
    a.correct("r2", "x", "q", 5, "s2", target="r1")
    assert a.rows["r1"]["状態"] == "取り消し" and a.at("x", 5)["答え"] == "q"
    b = PL.PlaceLedger()
    b.record("r1", "x", "p", 5, "s1")
    b.move("r2", "x", "p", "q", 6, "s2")
    assert b.at("x", 5)["答え"] == "p" and b.at("x")["答え"] == "q" and b.at("x", 4)["結果"] == "不明"


def test_pending_without_target_and_replay_counts_once():
    a = PL.PlaceLedger()
    a.record("r1", "x", "p", 5, "s1")
    a.correct("r2", "x", "q", 5, "s2")
    a.correct("r2", "x", "q", 5, "s2")
    assert a.rows["r1"]["状態"] == "有効" and a.at("x", 5)["結果"] == "未確定"
    assert a.count()["記録"] == 2 and a.count()["再提示"] == 1
