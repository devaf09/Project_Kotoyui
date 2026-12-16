"""答えへの照らしの反証の診断の道具の形のテスト（空の解析と、手で組んだ値だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_answer_check2_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    its = T.items()
    assert len(its) == 16 and [i["期待"] for i in its].count("否") == 1 and [i["期待"] for i in its].count("有") == 3
    assert all(len(i["場面の文"]) == 1 for i in its)


def test_passed_counts_on_hand_made_values():
    v = dict(口={"表から引く口": dict(後=dict(照らした行=[dict(行="S-1", 種類="予定", 点=dict(物="同じ", 先="記録に欠け", 日="同じ", 時刻="記録に欠け"))]))})
    p = T.passed(v)
    assert len(p["記録に欠け"]) == 2 and p["予定の行"] == [["表から引く口", "S-1"]]
    assert T.passed({}) == dict(記録に欠け=[], 予定の行=[])


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert len(r["問い"]) == 16 and "通った記録に欠けの点" in r["数え"] and "照らしに 1 度も掛からなかった場面" in r["数え"]
    assert len(T.lines_of(r)) >= 17
