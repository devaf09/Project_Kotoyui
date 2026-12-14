"""所在の記録の表 v0.2 の形のテスト（試験の例とは別の小さい例）。"""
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


def test_save_and_load_keep_rows_marks_and_answers(tmp_path):
    a = PL.PlaceLedger()
    a.record("R1", "x", "p", 1, "s")
    a.correct("R2", "x", "q", 1, "t", "R1")
    a.move("R3", "x", "q", "p", 3, "u")
    a.record("R1", "x", "p", 1, "s")
    path = str(tmp_path / "l.json")
    a.save(path)
    b = PL.load(path)
    assert b.table() == a.table() and b.count() == a.count()
    for d in (None, 0, 1, 2, 3, 30):
        assert b.at("x", d) == a.at("x", d) and b.at("x", d, deny_all=True) == a.at("x", d, deny_all=True)


def test_load_refuses_changed_file(tmp_path):
    import pytest
    a = PL.PlaceLedger()
    a.record("R1", "x", "p", 1, "s")
    path = str(tmp_path / "l.json")
    a.save(path)
    with open(path, "a", encoding="utf-8") as f:
        f.write(" ")
    with pytest.raises(ValueError):
        PL.load(path)
