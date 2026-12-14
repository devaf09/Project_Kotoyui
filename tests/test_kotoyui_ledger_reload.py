"""所在の表の読み直しの形のテスト（別の工程も実際に立ち上げる）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ledger_reload_run as R  # noqa: E402


def test_a_b_c_agree_on_all_questions(tmp_path):
    res = R.run(str(tmp_path), R.in_new_process)
    for v in res["場合"].values():
        assert v["B一致"] and v["C一致"] and v["一致した問い"]["C"] == v["一致した問い"]["全体"] == 12


def test_replay_after_load_and_broken_files(tmp_path):
    res = R.run(str(tmp_path), None)
    r = res["場合"]["訂正→3日目戻し"]["再提示"]
    assert r["R1の状態"] == "取り消し" and r["件数が同じ"] and r["答えが同じ"] and r["再提示の数"] == 1
    for v in res["異常系"].values():
        assert v["止まった"] and v["先に読んだ表の答えが同じ"]
