"""解けた時の形を自分で残す診断の道具の形のテスト（空の解析と、手で組んだ値だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_keep_run as K  # noqa: E402


def test_arms_fixed():
    assert len(K.ARMS) == 8 and K.START == "抜く" and K.PROMPT_POINT == "物"
    assert [a["保存"] for a in K.ARMS.values()] == ["条件", "条件", "無効", "必ず", "条件", "条件", "条件", "条件"]
    assert [a.get("合わせ方") for a in K.ARMS.values()][-2:] == ["別の行", "別の行・補う"] and len(K.SECOND_REPLIES) == 2
    assert K.ARMS["① 埋まる"]["返事"] == K.ARMS["③ 埋まるが保存は無効"]["返事"] and K.ARMS["② 未解決"]["返事"] == K.ARMS["④ 未解決だが保存する"]["返事"]


def test_merge_fills_only_lacking_fields_and_keeps_negation():
    orig = dict(物=None, 先="鞄", 日=18, 実行=True, 否定=[])
    ok = K.merge(orig, dict(物="消しゴム", 先=None, 日=None, 実行=True, 否定=[]), ["物"])
    assert ok["物"] == "消しゴム" and ok["先"] == "鞄" and ok["日"] == 18 and ok["実行"] is True and ok["否定"] == []
    neg = K.merge(orig, dict(物="消しゴム", 実行=True, 否定=["ない"]), ["物"])
    assert neg["否定"] == ["ない"]
    none = K.merge(orig, dict(物=None, 実行=False), ["物"])
    assert none == orig


def test_build_puts_filled_row_into_table():
    L, rows = K.build([dict(物="消しゴム", 先="鞄", 日=18, 実行=True, 否定=[])])
    assert rows[0]["表"]["結果"] == "記録" and rows[0]["読み"]["否定"] == []
    L2, rows2 = K.build([dict(物=None, 先="鞄", 日=18, 実行=True)])
    assert rows2[0]["表"]["結果"] == "保留" and rows2[0]["表"]["足りない"] == ["物"]


def test_act_run_accepts_kept_shapes():
    import kotoyui_ask_trouble_act_run as A
    res = A.run(lambda s, sents=False: [], {}, {"残した経験": dict(形={"結合": ["x"], "分離": ["x"]}, 中身=[], how=A.ASKING)})
    assert "数え" in res


def test_run_with_empty_parse_keeps_shape():
    out = K.run(lambda s, sents=False: [])
    assert "止まった" in out and K.lines_of(out)
