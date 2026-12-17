"""候補の範囲の診断の道具の形のテスト（解析は手で組んだ語の並び。記事の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_relation_scope_run as S  # noqa: E402


def sent(obj, verb):
    return [(1, obj, "NOUN", 3, "obj", obj), (2, "を", "ADP", 1, "case", "を"), (3, verb, "VERB", 0, "ROOT", verb), (4, "。", "PUNCT", 3, "punct", "。")]


SENTS = ["傘を干す。", "鉢を運ぶ。", "皿を洗う。", "本を読む。", "職人が鉢を運ぶ。"]
LAST = [(1, "職人", "NOUN", 5, "nsubj", "職人"), (2, "が", "ADP", 1, "case", "が"), (3, "鉢", "NOUN", 5, "obj", "鉢"), (4, "を", "ADP", 3, "case", "を"),
        (5, "運ぶ", "VERB", 0, "ROOT", "運ぶ"), (6, "。", "PUNCT", 5, "punct", "。")]
TOKS = {"傘を干す。": sent("傘", "干す"), "鉢を運ぶ。": sent("鉢", "運ぶ"), "皿を洗う。": sent("皿", "洗う"), "本を読む。": sent("本", "読む"), "職人が鉢を運ぶ。": LAST,
        "職人が鉢を運ぶか。": LAST}
parse = lambda s, sents=False: TOKS[s]  # noqa: E731
Q = [dict(id="01", q="職人が鉢を運ぶか。")]


def test_scopes_are_nested_and_edges_get_one_side():
    assert S.rows_of(5, 1) == {S.SCOPES[0]: [1], S.SCOPES[1]: [1, 2], S.SCOPES[2]: [1, 2, 3, 4, 5]}
    assert S.rows_of(5, 3)[S.SCOPES[1]] == [2, 3, 4]


def test_points_do_not_change_with_scope_and_a_new_candidate_can_take_the_top():
    res = S.run(parse, dict(記事=1, 文=SENTS), Q)
    r = res["問いごと"][0]
    assert r["回答"] == S.UNMEASURED
    k = r["出発の行"]
    whole = r["範囲"][S.SCOPES[2]]
    assert whole["候補の数"] == 5 and whole["首位"][S.P.MODES[1]] == [[5, 5]]
    assert r["範囲"][S.SCOPES[0]]["候補の数"] == 1 and r["範囲"][S.SCOPES[0]]["行"] == [k]
    by = {(c["行"], c["述語の位置"]): c["点"] for c in r["候補"]}
    assert by[(5, 5)][S.P.MODES[0]] == 3 and by[(2, 3)][S.P.MODES[0]] == 2 and by[(1, 3)][S.P.MODES[0]] == 0


def test_all_zero_is_reported_apart():
    res = S.run(parse, dict(記事=1, 文=SENTS[:1] + SENTS[2:4]), Q)
    r = res["問いごと"][0]
    assert r["範囲"][S.SCOPES[2]]["全部が零点"][S.P.MODES[0]] is True
    assert r["範囲"][S.SCOPES[2]]["首位の同点の数"][S.P.MODES[0]] == 3


# 「職人が鉢を運ぶと、子どもは皿を洗わなかった。」（2 つの述語。否定と別の主体は後ろの述語に在る）
TWO = [(1, "職人", "NOUN", 5, "nsubj", "職人"), (2, "が", "ADP", 1, "case", "が"), (3, "鉢", "NOUN", 5, "obj", "鉢"), (4, "を", "ADP", 3, "case", "を"),
       (5, "運ぶ", "VERB", 11, "advcl", "運ぶ"), (6, "と", "SCONJ", 5, "mark", "と"), (7, "子ども", "NOUN", 11, "nsubj", "子ども"), (8, "は", "ADP", 7, "case", "は"),
       (9, "皿", "NOUN", 11, "obj", "皿"), (10, "を", "ADP", 9, "case", "を"), (11, "洗う", "VERB", 0, "ROOT", "洗わ"), (12, "ない", "AUX", 11, "aux", "なかっ"), (13, "た", "AUX", 11, "aux", "た"), (14, "。", "PUNCT", 11, "punct", "。")]


def test_pairs_are_one_step_both_ways_and_do_not_change_points_or_top():
    sents = ["傘を干す。", "職人が鉢を運ぶと、子どもは皿を洗わなかった。"]
    toks = dict(TOKS)
    toks[sents[1]] = TWO
    res = S.run(lambda s, sents=False: toks[s], dict(記事=1, 文=sents), Q)
    r = res["問いごと"][0]
    whole = r["範囲"][S.SCOPES[2]]
    assert whole["首位"][S.P.MODES[0]] == [[2, 5]]
    assert whole["対"][S.P.MODES[0]] == [dict(首位=[2, 5], 対=[dict(相手=[2, 11], 向き="上", 掛かり方="advcl")])]
    assert whole["対の数"][S.P.MODES[0]] == 1 and res["数え"]["対の在る候補の数"] == 2
    by = {(c["行"], c["述語の位置"]): c["点"] for c in r["候補"]}
    assert by[(2, 5)][S.P.MODES[0]] == 3 and by[(2, 11)][S.P.MODES[0]] == 0
