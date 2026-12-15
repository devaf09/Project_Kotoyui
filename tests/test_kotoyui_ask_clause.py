"""節ごとの内容語の比べの道具の形のテスト（空の解析と、形だけの作り物の並び。値は確かめない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_clause_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.REPLIES) == 5 and set(T.Q) == {"缶", "籠"}
    for a, b in T.PAIRS.values():
        assert a in T.REPLIES and b in T.REPLIES


def test_parts_split_at_cut():
    toks = [(1, "a", "X", 0, "", "a"), (2, "、", "PUNCT", 0, "", "、"), (3, "b", "X", 0, "", "b")]
    assert set(T.parts(toks)) == {"全文", "節1", "節2"}
    assert set(T.parts(toks[:1])) == {"全文"}


def test_run_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["例"]) == set(T.REPLIES) and set(r["対"]) == set(T.PAIRS)
    for v in r["例"].values():
        for y in v["部分"].values():
            assert set(y) >= {"直接", "波", "共通の数", "その候補だけの共通の数"}
