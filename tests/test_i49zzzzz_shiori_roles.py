"""栞・役割の数 v0.1（掲示板 #467）の確かめ。解析器の代わりに手で書いた語の並び（架空）。"""
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))

import i49zzzzz_shiori_roles as R  # noqa: E402


def give(a, b, o, a_first=True):
    """「a が b に o を渡す」の語の並び（a_first=False なら b に a が の語順）。"""
    x, xp, xd, y, yp, yd = (a, "が", "nsubj", b, "に", "obl") if a_first else (b, "に", "obl", a, "が", "nsubj")
    return [(1, x, "NOUN", 7, xd, x), (2, xp, "ADP", 1, "case", xp), (3, y, "NOUN", 7, yd, y), (4, yp, "ADP", 3, "case", yp),
            (5, o, "NOUN", 7, "obj", o), (6, "を", "ADP", 5, "case", "を"), (7, "渡す", "VERB", 0, "ROOT", "渡し")]


def take(r, g, o):
    """「r が g から o を受け取る」。"""
    return [(1, r, "NOUN", 7, "nsubj", r), (2, "が", "ADP", 1, "case", "が"), (3, g, "NOUN", 7, "obl", g), (4, "から", "ADP", 3, "case", "から"),
            (5, o, "NOUN", 7, "obj", o), (6, "を", "ADP", 5, "case", "を"), (7, "受け取る", "VERB", 0, "ROOT", "受け取っ")]


def carry(a, l, o):
    return [(1, a, "NOUN", 7, "nsubj", a), (2, "が", "ADP", 1, "case", "が"), (3, l, "NOUN", 7, "obl", l), (4, "に", "ADP", 3, "case", "に"),
            (5, o, "NOUN", 7, "obj", o), (6, "を", "ADP", 5, "case", "を"), (7, "運ぶ", "VERB", 0, "ROOT", "運ん")]


S = {"甲が乙に箱を渡す": give("甲", "乙", "箱"), "乙が甲から箱を受け取る": take("乙", "甲", "箱"),
     "丁に丙が袋を渡す": give("丙", "丁", "袋", a_first=False), "丁が丙から袋を受け取る": take("丁", "丙", "袋"),
     "甲が乙から箱を受け取る": take("甲", "乙", "箱"),
     "戊が己に札を渡す": give("戊", "己", "札"), "戊に己が札を渡す": give("己", "戊", "札", a_first=False), "戊が庚に札を運ぶ": carry("戊", "庚", "札")}
S.update({
    "誰が札を受け取る？": [(1, "誰", "PRON", 4, "nsubj", "誰"), (2, "が", "ADP", 1, "case", "が"), (3, "札", "NOUN", 4, "obj", "札"), (4, "受け取る", "VERB", 0, "ROOT", "受け取る")],
    "誰から札を受け取る？": [(1, "誰", "PRON", 4, "obl", "誰"), (2, "から", "ADP", 1, "case", "から"), (3, "札", "NOUN", 4, "obj", "札"), (4, "受け取る", "VERB", 0, "ROOT", "受け取る")],
    "札を受け取ったのは誰？": [(1, "札", "NOUN", 2, "obj", "札"), (2, "受け取る", "VERB", 4, "csubj", "受け取っ"), (3, "は", "ADP", 2, "case", "は"), (4, "誰", "PRON", 0, "ROOT", "誰")],
})
parse = lambda s: [tuple(t) for t in S[s]]
PAIRS = [dict(ID="T1", 前="甲が乙に箱を渡す", 後="乙が甲から箱を受け取る"), dict(ID="T2", 前="丁に丙が袋を渡す", 後="丁が丙から袋を受け取る")]
TARGET = ("受け取る", "nsubj", "が")


def sup(st, s):
    return {r["原形"]: r["支持数"] for r in R.read(st, s, TARGET, parse)["名詞"]}


def test_empty_state_gives_zero_support_and_records_ties():
    st = R.new_state()
    r = R.read(st, "戊が己に札を渡す", TARGET, parse)
    assert [x["支持数"] for x in r["名詞"]] == [0, 0, 0] and r["最大の名詞の数"] == 3 and r["選択"] == "しない"


def test_counts_follow_roles_not_names_or_positions():
    st = R.new_state()
    rows = R.learn(st, PAIRS, parse)
    assert [x["重なった名詞の数"] for x in rows] == [3, 3] and st["経験の対"] == 2
    assert sup(st, "戊が己に札を渡す") == {"戊": 0, "己": 2, "札": 0}
    assert sup(st, "戊に己が札を渡す") == {"戊": 2, "己": 0, "札": 0}
    assert sup(st, "戊が庚に札を運ぶ") == {"戊": 0, "庚": 0, "札": 0}


def test_swapped_names_reverse_the_support():
    st = R.new_state()
    R.learn(st, [dict(ID="E1", 前="甲が乙に箱を渡す", 後="甲が乙から箱を受け取る")], parse)
    assert sup(st, "戊が己に札を渡す") == {"戊": 1, "己": 0, "札": 0}


def test_save_load_and_recount_match_and_tamper_stops():
    st = R.new_state()
    R.learn(st, PAIRS, parse)
    back = R.load(R.dump(st))
    again = R.new_state()
    R.learn(again, PAIRS, parse)
    assert back == again == st
    bad = R.dump(st).replace('": 2', '": 3', 1)
    with pytest.raises(AssertionError):
        R.load(bad)


def test_ask_passes_only_directly_attached_who_and_marks_states():
    st = R.new_state()
    R.learn(st, PAIRS, parse)
    sents = [dict(ID="U1", 文="戊が己に札を渡す"), dict(ID="U3", 文="戊が庚に札を運ぶ")]
    p = R.ask(st, "誰が札を受け取る？", sents, parse)
    assert p["渡せた鍵"] == ["受け取る", "nsubj", "が"]
    assert [x["状態"] for x in p["読み出し"]] == ["支持が一人に偏った", "キーは出たが表と合わず支持0"]
    q = R.ask(st, "誰から札を受け取る？", sents, parse)
    assert q["渡せた鍵"] == ["受け取る", "obl", "から"]
    assert {r["原形"]: r["支持数"] for r in q["読み出し"][0]["名詞"]} == {"戊": 2, "己": 0, "札": 0}
    r = R.ask(st, "札を受け取ったのは誰？", sents, parse)
    assert r["渡せた鍵"] is None and r["状態"] == "問いからキーが出ない" and r["読み出し"].startswith("役割を抽出できず")
    empty = R.ask(R.new_state(), "誰が札を受け取る？", sents, parse)
    assert [x["状態"] for x in empty["読み出し"]] == ["キーは出たが表と合わず支持0"] * 2
