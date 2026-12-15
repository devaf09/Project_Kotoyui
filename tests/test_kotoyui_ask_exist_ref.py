"""有無の問いで保留の行を参照する形のテスト（解析器なし）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_exist_ref_run as T  # noqa: E402


def R(物, 先, 日, 実行=True, 否定=()):
    return dict(物=物, 元=None, 先=先, 日=日, 実行=実行, 否定=list(否定))


def rows_of(rs):
    L, rows = T.E.build(rs)
    for x, r in zip(rows, rs):
        x["読み"]["否定"] = r["否定"]
    return L, rows


def q(先, 日):
    return dict(欄="有無", 値=dict(物=None, 先=先, 日=日))


def test_refer_kinds():
    L, rows = rows_of([R("本", "鞄", 5), R(None, "籠", 5), R(None, "鉢", 6, False, ["ない"]), R("傘", "瓶", 8, False, ["ない"]), R("鉛筆", "鞄", 8, False)])
    assert T.refer(L, rows, q("鞄", 5))["答え"] == "有り"
    assert T.refer(L, rows, q("籠", 5)) == dict(答え="有り（物の名は不明）", 物=[None], 根拠=["S-2"], 判断="a")
    assert T.refer(L, rows, q("鉢", 6))["答え"] == "無し"
    assert T.refer(L, rows, q("瓶", 8))["答え"] == "実行不明"
    assert T.refer(L, rows, q("鞄", 8))["判断"] == "d"
    assert T.refer(L, rows, q("籠", 9))["答え"] == "不明（記録なし）"


def test_grade():
    assert T.grade("有り（物の名は不明）", "有り") == "一致"
    assert T.grade("表に無い", "有り") == "控えめ"
    assert T.grade("無し", "不明") == "断定しすぎ"
    assert T.grade(dict(有無="有り", 物=["何"]), "有り") == "一致"
    assert len(T.run(lambda s: [])["材料"]["V"]["問い"]) == 5
