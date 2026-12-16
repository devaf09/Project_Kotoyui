"""裏付けの条件を変えた対照の診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_answer_check_run as AC  # noqa: E402
import kotoyui_ask_answer_check3_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def row(rid, thing, dst, day, when, kind="肯定", res="記録"):
    return dict(行=rid, 結果=res, 物=thing, 先=dst, 日=day, 時刻=when, 種類=kind)


def test_material_fixed():
    assert len(T.NEW) == 7 and [v[3] for v in T.NEW.values()].count("有") == 3


def test_supports_three_rules_on_hand_made_rows():
    asked = dict(物=None, 先="k", 日=3, 時刻=["a"])
    no_time = AC.check(asked, row("S-1", "x", "k", 3, []))           # 問いが指定した時刻が欠け
    no_thing = AC.check(asked, row("S-1", None, "k", 3, ["a"]))      # 問いが指定しない物が欠け
    full = AC.check(asked, row("S-1", "x", "k", 3, ["a"]))
    assert [T.supports(no_time, r) for r in T.RULES] == [True, False, False]
    assert [T.supports(no_thing, r) for r in T.RULES] == [True, True, False]
    assert [T.supports(full, r) for r in T.RULES] == [True, True, True]
    assert T.supports(AC.check(asked, row("S-1", "x", "k", 3, ["a"], "否定")), "旧") is False


def test_marks_do_not_sum_partial_rows():
    asked = dict(物="x", 先="k", 日=3, 時刻=["a"])
    a = AC.check(asked, row("S-1", "x", "k", 3, []))
    b = AC.check(asked, row("S-2", None, "k", 3, ["a"], res="保留"))
    assert T.marks(asked, "有りの側", [a, b], "旧")["印"] == [] and T.marks(asked, "有りの側", [a, b], "新")["印"] == ["A"]
    assert T.marks(asked, "どちらでもない", [b], "旧")["印"] == ["C"] and T.marks(asked, "どちらでもない", [b], "新")["印"] == []
    neg = AC.check(asked, row("S-1", "x", "k", 3, ["a"], "否定", "保留"))
    assert T.marks(asked, "どちらでもない", [neg], "新")["印"] == ["B"]


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert [len(v) for v in r["材料"].values()] == [22, 16, 7]
    assert all("前・新" in v and "後・厳" in v for v in r["数え"].values())
    assert len(T.lines_of(r)) >= 13
