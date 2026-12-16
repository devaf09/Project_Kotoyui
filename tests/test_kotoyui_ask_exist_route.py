"""有無の要求の渡し先の診断の道具の形のテスト（空の解析と、手で組んだ値だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_exist_route_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.SCENES) == 4 and len(T.ASKS) == 10
    assert {k for _, k, *_ in T.ASKS.values()} == {"物だけ", "先だけ", "両方", "該当なし"}
    assert all(s in T.SCENES for s, *_ in T.ASKS.values())


def test_side_three_ways():
    assert T.side(dict(有無="有り", 物=["x"])) == "有りの側" and T.side("有り（物の名は不明）") == "有りの側"
    assert T.side("無し") == "無し"
    assert T.side("表に無い") == T.side("不明（記録なし）") == T.side("実行不明") == "どちらでもない"


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["問い"]) == set(T.ASKS) and set(r["数え"]) == {"表から引く口", "参照の口", "振り分け"}
    assert len(T.lines_of(r)) >= 12
