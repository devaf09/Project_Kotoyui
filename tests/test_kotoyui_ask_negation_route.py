"""否定の根拠の運ばれ方の診断の道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_negation_route_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.SCENES) == 6 and set(T.SCENES) == set(T.WANT) and T.SCENES["5 記録なし"] == []
    assert T.SCENES["6 名を挙げた否定と別の物"] == [T.NEG, T.OTHER]


def test_marks_on_hand_made_rows():
    toks = [(1, "x", "NOUN", 3, "obl", "x"), (2, "も", "ADP", 1, "case", "も"), (3, "v", "VERB", 0, "ROOT", "v"), (4, "ない", "AUX", 3, "aux", "なかっ")]
    m = T.marks(toks)
    assert m["否定の語"] == [[4, "なかっ", "AUX", "aux"]] and m["も"] == [[2, 1, "case"]]
    assert T.marks([]) == dict(否定の語=[], も=[])


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["場面"]) == set(T.SCENES) and len(r["数え"]) == 4
    assert all("人の期待" in v for v in r["場面"].values())
    assert len(T.lines_of(r)) >= 7
