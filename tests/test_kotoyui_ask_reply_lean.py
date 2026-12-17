"""返答の寄りの診断の道具の形のテスト（解析は手で組んだ語の並び。材料の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_reply_lean_run as L  # noqa: E402

FLAT, ROLE = L.MODES


def sent(time, obj, verb, who=None, rel="obj"):
    """時 に （人物X が） 物 を 動作。"""
    n = 7 if who else 5
    t = [(1, time, "NOUN", n, "obl", time), (2, "に", "ADP", 1, "case", "に")]
    if who:
        t += [(3, "人物", "NOUN", 4, "compound", "人物"), (4, who, "NOUN", n, "nsubj", who)]
    k = len(t)
    return t + [(k + 1, obj, "NOUN", n, rel, obj), (k + 2, "を", "ADP", k + 1, "case", "を"), (n, verb, "VERB", 0, "ROOT", verb)]


TOKS = {"夕方に鉢を運ぶ": sent("夕方", "鉢", "運ぶ"), "夕方に皿を洗う": sent("夕方", "皿", "洗う"), "朝に鉢を運ぶ": sent("朝", "鉢", "運ぶ"), "朝に鉢を洗う": sent("朝", "鉢", "洗う"),
        "夕方に人物Aが鉢を運ぶ": sent("夕方", "鉢", "運ぶ", "a"), "朝に人物Bが鉢を運ぶ": sent("朝", "鉢", "運ぶ", "b"), "朝に鉢が運ぶ": sent("朝", "鉢", "運ぶ", rel="nsubj"),
        "鉢を洗い夕方に運ぶ": [(1, "鉢", "NOUN", 3, "obj", "鉢"), (2, "を", "ADP", 1, "case", "を"), (3, "洗う", "VERB", 6, "advcl", "洗い"), (4, "夕方", "NOUN", 6, "obl", "夕方"),
                       (5, "に", "ADP", 4, "case", "に"), (6, "運ぶ", "VERB", 0, "ROOT", "運ぶ")]}
QS = [dict(id="q1", q="夕方に鉢を運ぶ"), dict(id="q2", q="夕方に皿を洗う"), dict(id="q3", q="朝に鉢を運ぶ"), dict(id="q4", q="朝に鉢を洗う")]


def run(*texts):
    res = L.run(lambda s: TOKS[s], [dict(場面=1, 問い=QS, 返答=[dict(id="r%d" % i, 文=t) for i, t in enumerate(texts, 1)])])
    return res, res["行"]


def points(row, mode):
    return [row["点"][mode][k] for k in ("q1", "q2", "q3", "q4")]


def test_points_and_differences_match_the_hand_count():
    _, (a, b) = run("夕方に人物Aが鉢を運ぶ", "朝に人物Bが鉢を運ぶ")
    for m in L.MODES:
        assert points(a, m) == [3, 1, 2, 1] and a["差"][m] == {"前の差": 1, "後の差": 0}
        assert points(b, m) == [2, 0, 3, 2] and b["差"][m] == {"前の差": -1, "後の差": -2}
    assert a["合った語"][FLAT]["q1"] == [sorted(["夕方", "鉢", "運ぶ"])]
    assert a["判断"] == L.UNMEASURED and a["保持"] == L.UNMEASURED


def test_no_reply_is_not_zero_points():
    res, (a, b) = run(None, "朝に鉢が運ぶ")
    assert a["候補"] == L.NO_CAND and "点" not in a and "差" not in a
    assert points(b, FLAT) == [2, 0, 3, 2] and points(b, ROLE) == [1, 0, 2, 1]
    assert res["数え"]["候補なしの数"] == 1 and res["数え"]["返答の数"] == 1


def test_split_reply_uses_the_higher_bundle_for_each_question():
    res, (a,) = run("鉢を洗い夕方に運ぶ")
    assert a["束の数"] == 2 and res["数え"]["束が分かれた返答の数"] == 1
    assert a["点"][FLAT]["束ごと"] == {"q1": [1, 2], "q2": [1, 1], "q3": [1, 1], "q4": [2, 0]}
    assert points(a, FLAT) == [2, 1, 1, 2] and a["使った束"][FLAT]["q2"] == [0, 1]
