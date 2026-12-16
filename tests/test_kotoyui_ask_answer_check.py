"""答えへの照らしの診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_answer_check_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def row(rid, thing, dst, day, when, kind, res="記録"):
    return dict(行=rid, 結果=res, 物=thing, 先=dst, 日=day, 時刻=when, 種類=kind)


def test_material_is_22_items():
    its = T.items()
    assert len(its) == 22 and sum(i["期待"] == "否" for i in its) == 4 and all(i["期待"] in T.SIDE for i in its)


def test_cmp_four_values():
    assert T.cmp(None, "x") == "指定なし" and T.cmp([], ["a"]) == "指定なし"
    assert T.cmp("x", None) == "記録に欠け" and T.cmp(["a"], []) == "記録に欠け"
    assert T.cmp("x", "x") == "同じ" and T.cmp(["a"], ["b"]) == "違う"


def test_marks_on_hand_made_rows():
    req = dict(物="x", 先="k", 日=3, 時刻=["a"])
    other = T.check(req, row("S-2", "y", "k", 3, ["a"], "肯定"))
    late = T.check(req, row("S-1", "x", "k", 3, ["b"], "肯定"))
    neg = T.check(req, row("S-1", "x", "k", 3, ["a"], "否定", "保留"))
    good = T.check(req, row("S-1", "x", "k", 3, ["a"], "肯定"))
    assert T.marks(req, "有りの側", [other])["印"] == ["A"] and T.marks(req, "有りの側", [late])["印"] == ["A"]
    assert T.marks(req, "有りの側", [good])["印"] == []
    assert T.marks(req, "有りの側", [other, neg])["印"] == ["A", "B"]
    assert T.marks(req, "どちらでもない", [neg])["印"] == ["B"] and T.marks(req, "どちらでもない", [good])["印"] == ["C"]
    # 別々の行の部分一致は合算しない: 物だけ合う行と時刻だけ合う行が在っても A。
    assert T.marks(req, "有りの側", [late, other])["印"] == ["A"]
    # 物の指定が無い問いでは、否定の行は印にせず別記。
    req2 = dict(req, 物=None)
    m = T.marks(req2, "どちらでもない", [T.check(req2, row("S-1", "x", "k", 3, ["a"], "否定", "保留"))])
    assert m["印"] == [] and len(m["別記"]) == 1


def test_kind_of():
    assert T.kind_of(dict(実行=True, 否定=[])) == "肯定" and T.kind_of(dict(実行=False, 否定=["ない"])) == "否定" and T.kind_of(dict(実行=False, 否定=[])) == "予定"


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert len(r["問い"]) == 22 and len(r["数え"]) == 5
    assert len(T.lines_of(r)) >= 23
