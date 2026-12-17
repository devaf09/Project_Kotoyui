"""出来事の板の診断の道具の形のテスト（束は手で組む。記事の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_event_board_run as X  # noqa: E402


def bundle(at, verb, kids=(), links=()):
    """kids = [(語の番号, 役, 語)]、links = [(相手の位置, 向き, 掛かり方)]。"""
    ws = [dict(位置=at, 原形=verb, 品詞="VERB", 役="述語", 段=0)] + [dict(位置=i, 原形=w, 品詞="NOUN", 役=r, 段=1) for i, r, w in kids]
    return dict(述語の位置=at, 述語=verb, 述語の品詞="VERB", 語=ws, 接続=[dict(位置=i, 向き=d, 掛かり方=r) for i, d, r in links], 大きさ=len(ws))


TWO = [bundle(5, "運ぶ", [(1, "nsubj", "職人"), (3, "obj", "鉢")], [(9, "上", "advcl")]), bundle(9, "洗う", [(7, "nsubj", "客"), (8, "obj", "皿")], [(5, "下", "advcl")])]
CUT = [bundle(4, "包み", [(2, "nsubj", "客")], [(6, "上", "obj")]), bundle(6, "買う", [], [(4, "下", "obj")])]


def parts(src, bs):
    return X.events_of(src, bs), X.links_of(src, bs)


def test_only_links_with_two_different_subjects_are_kept_apart():
    ev, links = parts((1, 1), TWO)
    assert links == [((1, 1, 9), (1, 1, 5), "advcl")] and X.apart(ev, links) == links
    ev, links = parts((1, 2), CUT)
    assert len(links) == 1 and X.apart(ev, links) == []


def test_proofs_are_a_set_and_undo_goes_back():
    ev, links = parts((1, 2), CUT)
    ps = X.proofs_at([(links[0], X.SAME)])
    assert [len(p) for p in ps] == [0, 1, 1, 2, 0]
    tabs = [X.board(ev, links, p) for p in ps]
    up = (1, 2, 6)
    assert tabs[1][(up, "obj")] == {"包み"} and tabs[1][(up, "obj>nsubj")] == {"客"} and (up, "obj") not in tabs[0] and (up, "nsubj") not in tabs[1]
    assert tabs[1] == tabs[2] == tabs[3] and tabs[4] == tabs[0] and all(tabs[1][k] == v for k, v in tabs[0].items())


def test_calling_them_apart_changes_the_reading_only():
    ev, links = parts((1, 1), TWO)
    ps = X.proofs_at([(links[0], X.OTHER)])
    assert X.reading(links[0], ps[0]) == X.YET and X.reading(links[0], ps[1]) == X.OTHER
    assert X.board(ev, links, ps[1]) == X.board(ev, links, ps[0])


def test_the_named_wave_tells_the_subjects_apart_and_the_unnamed_one_does_not():
    ev, links = parts((1, 1), TWO)
    given = [(links[0], X.OTHER)]
    res = X.scope_run(ev, links, given, X.Symbols(*X.order_of(X.board(ev, links, frozenset()))))
    top = [w for w in res["波"] if w["次元"] == 1024]
    assert all(w["合う"] == w["引く組"] == 6 and w["相手の主語"][0]["並ぶか上"] is False for w in top if w["持ち方"] == "C波")
    assert all(w["合う"] < 6 for w in top if w["持ち方"] == "B波")
    assert all(all(w["段の点が同じ"].values()) for w in res["波"])


def test_judge_wants_the_whole_set_and_no_tie_at_the_edge():
    assert X.judge({"鉢": 1.0, "皿": 0.9, "客": 0.1}, {"鉢", "皿"})[:2] == (True, 0.8)
    assert X.judge({"鉢": 1.0, "皿": 0.5, "客": 0.5}, {"鉢", "皿"})[0] is False
    assert X.judge({"鉢": 1.0, "皿": 0.5, "客": 0.5}, {"皿"})[0] is False
    assert X.crossed({"客": 0.5, "職人": 0.5}, {"職人"}, {"客"}) is True and X.crossed({"客": 0.5}, {"客"}, {"客"}) is None


def test_spans_follow_the_line_and_leave_a_gap_unmeasured():
    toks = [(1, "鉢", "NOUN", 0, "ROOT", "鉢"), (2, "を", "ADP", 1, "case", "を"), (3, "鉢", "NOUN", 1, "dep", "鉢")]
    assert X.spans("鉢を 鉢", toks) == {1: (0, 1), 2: (1, 2), 3: (3, 4)}
    assert X.spans("鉢で鉢", toks) == {1: (0, 1), 2: None, 3: None}


def test_a_changed_parse_stops_the_run():
    toks = [(1, "鉢", "NOUN", 0, "ROOT", "鉢")]
    good = X.P.bundles(toks)
    bad = [dict(good[0], 述語="皿")]
    res = X.run(lambda t: toks, [], [], {"文": [{"名": ["場面", "r"], "文": "鉢", "束": bad}]})
    assert res["確かめが全部同じ"] is False and "範囲ごと" not in res
    assert X.run(lambda t: toks, [], [], {"文": [{"名": ["場面", "r"], "文": "鉢", "束": good}]})["文字の範囲"]["欠測"] == 0
