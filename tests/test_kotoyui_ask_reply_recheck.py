"""必要な点だけ聞いて問い直す診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_answer_check3_run as AC3  # noqa: E402
import kotoyui_ask_answer_check_run as AC  # noqa: E402
import kotoyui_ask_reply_recheck_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def hand(rows, side="有りの側"):
    """手で組んだ、段 1 の形（1 つの口）。"""
    req = dict(物=None, 先="k", 日=3, 時刻=["a"])
    chk = [AC.check(req, r) for r in rows]
    x = dict(答え="有り", 側=side, 根拠の行=[r["行"] for r in rows], 後=dict(照らした行=chk, 決めごと={T.RULE: AC3.marks(req, side, chk, T.RULE)}))
    return dict(要求=req, 行=rows, 口={"参照の口": x})


def row(rid, when):
    return dict(行=rid, 結果="記録", 物="x", 先="k", 日=3, 時刻=when, 種類="肯定")


def test_material_fixed():
    assert sorted(T.items()) == ["N1a", "N1b", "N3", "N4"] and list(T.REPLIES) == list(T.MEANING) and len(T.REPLIES) == 4


def test_recheck_only_touches_the_copy_of_the_target_row():
    v = hand([row("S-1", []), row("S-2", ["b"])])
    keep = [dict(r) for r in v["行"]]
    same = T.recheck(v, "朝")                       # 朝 は手の行の時刻 a と違うので 違う に成る
    assert v["行"] == keep and same["変わった行"] == ["S-1"] and same["口"]["参照の口"]["S1の時刻の点"] == "違う"
    none = T.recheck(v, "覚えてない")
    assert none["変わった行"] == [] and none["口"]["参照の口"]["根拠か印が変わった"] is False and none["口"]["参照の口"]["誤った更新"] is False


def test_recheck_mark_clears_when_the_filled_point_matches():
    v = hand([row("S-1", [])])
    v["要求"]["時刻"] = ["朝"]
    chk = [AC.check(v["要求"], r) for r in v["行"]]
    v["口"]["参照の口"]["後"] = dict(照らした行=chk, 決めごと={T.RULE: AC3.marks(v["要求"], "有りの側", chk, T.RULE)})
    got = T.recheck(v, "朝")["口"]["参照の口"]
    assert got["印_前"] == ["A"] and got["印_後"] == [] and got["裏付けの行_後"] == ["S-1"] and got["答えが変わった"] is False
    eve = T.recheck(v, "夕方")["口"]["参照の口"]
    assert eve["印_後"] == ["A"] and eve["S1の時刻の点"] == "違う"


def test_run_with_empty_parse_keeps_shape():
    res = T.run(empty)
    assert set(res["段1"]) == set(T.USE) and set(res["段2"]) == set(T.REPLIES) and set(res["段3"]) == set(T.ASKED)
    assert T.lines_of(res)
