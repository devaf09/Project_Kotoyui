"""困り方の形で解き方を取り出す診断の道具の形のテスト（空の解析と、手で組んだ値だけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_recall_run as T  # noqa: E402


def empty(text, sents=False):
    return []


def hand(side, sup, rows):
    """手で組んだ照らしの出力。rows = [(結果, {点: 状態})]。"""
    chk = [dict(行="S-%d" % i, 結果=r, 点=p) for i, (r, p) in enumerate(rows, 1)]
    return dict(口={T.MOUTH: {"側": side, "答え": "語-" + side, T.MODE: dict(照らした行=chk, 決めごと={T.RULE: dict(裏付けに数えた行=sup)})}})


def test_material_fixed():
    assert len(T.TAUGHT) == 4 and len(T.ASKS) == 13 and len({k for _, k in T.TAUGHT.values()}) == 4
    hows = {T.MAKE[k][2] for _, k in T.TAUGHT.values()}
    assert len(hows) == 4 and all(T.MAKE[k][2] in hows | {None} for _, k in T.ASKS.values()) and sum(T.MAKE[k][2] is None for _, k in T.ASKS.values()) == 2
    assert not {c["t"] for c, _ in T.TAUGHT.values()} & {T.C["t"]} and not {c["k"] for c, _ in T.TAUGHT.values()} & {T.C["k"]}


def test_shape_two_forms_from_hand_made_check():
    v = hand("有りの側", [], [("記録", {"物": "指定なし", "先": "同じ", "日": "同じ", "時刻": "記録に欠け"})])
    assert T.shape_of(v, "結合") == ["側:有りの側", "裏付け:無", "行:1", "時刻:記録に欠け"]
    assert T.shape_of(v, "分離") == ["側:有りの側", "裏付け:無", "行:1", "点:時刻", "記録に欠け"]
    assert T.shape_of(v, "分離・答えの語") == ["答え:語-有りの側", "裏付け:無", "行:1", "点:時刻", "記録に欠け"]
    assert T.shape_of(v, "結合・答えの語")[0] == "答え:語-有りの側" and T.shape_of(v, "結合・答えの語")[1:] == T.shape_of(v, "結合")[1:]
    none = hand("どちらでもない", [], [])
    assert T.shape_of(none, "結合") == ["側:どちらでもない", "裏付け:無", "行:0"]
    held = hand("有りの側", [], [("保留", {"物": "記録に欠け", "先": "同じ", "日": "同じ", "時刻": "同じ"})])
    assert "保留の行:有" in T.shape_of(held, "結合") and "点:物" in T.shape_of(held, "分離")


def test_cue_changes_only_the_input():
    s, c = ["a", "b"], ["x"]
    assert T.cue(s, c, "中身だけ") == ["x"] and T.cue(s, c, "形だけ") == ["a", "b"] and T.cue(s, c, "形×2＋中身") == ["a", "b", "a", "b", "x"]


def test_recall_direct_picks_nearest_and_marks_split_ties():
    mem = {"e1": (["a", "x"], "聞く"), "e2": (["b", "x"], "答える")}
    r = T.recall(["a", "y"], mem, "直接")
    assert r["一番近い"] == ["e1"] and r["取り出した解き方"] == "聞く" and r["同点で割れた"] is False
    tie = T.recall(["x"], mem, "直接")
    assert tie["同点で割れた"] is True and tie["取り出した解き方"] is None


def test_run_with_empty_parse_keeps_shape():
    res = T.run(empty)
    assert set(res["経験"]) == set(T.TAUGHT) and set(res["問い"]) == set(T.ASKS) and T.lines_of(res)
