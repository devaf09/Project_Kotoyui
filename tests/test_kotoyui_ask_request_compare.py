"""要求の読みと品名の不足の比べの道具の形のテスト（空の解析と、手で組んだ行だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_request_compare_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def test_material_fixed():
    assert len(T.ASKS) == 8 and len(T.RECORDS) == 2 and all(v[0].startswith(T.HEAD) for v in T.ASKS.values())
    assert set(T.WANT) == set(T.RECORDS)


def test_shape_and_pairs_on_hand_made_rows():
    toks = [(1, "a", "NOUN", 3, "nsubj", "a"), (2, "は", "ADP", 1, "case", "は"), (3, "x", "PRON", 0, "root", "x"), (4, "か", "PART", 3, "mark", "か")]
    s = T.shape(toks, True)
    assert s["表現"]["根だけ"] == "x" and s["直"] == [["a", "nsubj", "は"], ["か", "mark", ""]]
    assert "か" in s["表現"]["直の語も"] and "か" not in s["表現"]["直の語（緩め）"]
    items = {"p": ("物", {"k": "1"}), "q": ("物", {"k": "1"}), "r": ("品名", {"k": "1"}), "s": ("品名", {"k": "2"})}
    c = T.pairs(items, "k")
    assert c["同じ種類の対"] == 2 and c["うち同じ表現"] == 1 and c["違う種類の対"] == 4 and c["うち同じ表現に成った"] == 2 and c["表現の種類"] == 2


def test_run_and_print_shapes_with_empty_parse():
    r = T.run(empty)
    assert set(r["b"]["文"]) == set(T.ASKS) and set(r["c"]) == set(T.RECORDS)
    assert T.lines_of(r)


def test_hand_read_arm_reaches_the_table():
    r = T.part_c_hand()
    for v in r.values():
        assert v["表の行"] and v["表の行"][0]["入れ物"] == T.A and v["要求"]["有無"]["そのまま渡す"]["答え"]["有無"] == "有り"
        assert "止まった" in v["要求"]["品名"]["そのまま渡す"] or v["要求"]["品名"]["そのまま渡す"].get("答え") is not None
    assert set(T.run(empty)["c2"]) == {"語順を替えた文", "読みを人が渡す"}
