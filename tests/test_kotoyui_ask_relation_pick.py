"""同じ文の中の関係の順位づけの診断の道具の形のテスト（解析は手で組んだ語の並び。記事の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_relation_pick_run as R  # noqa: E402

# 「子どもが職人を呼ぶと、職人は子どもを呼ばなかった。」（向きが逆の 2 つの述語。後ろは否定）
ROW = [(1, "子ども", "NOUN", 5, "nsubj", "子ども"), (2, "が", "ADP", 1, "case", "が"), (3, "職人", "NOUN", 5, "obj", "職人"), (4, "を", "ADP", 3, "case", "を"),
       (5, "呼ぶ", "VERB", 11, "advcl", "呼ぶ"), (6, "と", "SCONJ", 5, "mark", "と"),
       (7, "職人", "NOUN", 11, "nsubj", "職人"), (8, "は", "ADP", 7, "case", "は"), (9, "子ども", "NOUN", 11, "obj", "子ども"), (10, "を", "ADP", 9, "case", "を"),
       (11, "呼ぶ", "VERB", 0, "ROOT", "呼ば"), (12, "ない", "AUX", 11, "aux", "なかっ"), (13, "た", "AUX", 11, "aux", "た"), (14, "。", "PUNCT", 11, "punct", "。")]
# 「職人が子どもを呼んだか。」
ASK = [(1, "職人", "NOUN", 5, "nsubj", "職人"), (2, "が", "ADP", 1, "case", "が"), (3, "子ども", "NOUN", 5, "obj", "子ども"), (4, "を", "ADP", 3, "case", "を"),
       (5, "呼ぶ", "VERB", 0, "ROOT", "呼ん"), (6, "だ", "AUX", 5, "aux", "だ"), (7, "か", "PART", 5, "mark", "か"), (8, "。", "PUNCT", 5, "punct", "。")]
# 「皿の不足は大きな問題である。」（名詞で終わる文。「ある」は述語に数えない）
NOUN = [(1, "皿", "NOUN", 3, "nmod", "皿"), (2, "の", "ADP", 1, "case", "の"), (3, "不足", "NOUN", 6, "nsubj", "不足"), (4, "は", "ADP", 3, "case", "は"),
        (5, "大きな", "ADJ", 6, "amod", "大きな"), (6, "問題", "NOUN", 0, "ROOT", "問題"), (7, "だ", "AUX", 6, "cop", "で"), (8, "ある", "VERB", 7, "fixed", "ある"), (9, "。", "PUNCT", 6, "punct", "。")]
OTHER = [(1, "傘", "NOUN", 3, "obj", "傘"), (2, "を", "ADP", 1, "case", "を"), (3, "干す", "VERB", 0, "ROOT", "干す"), (4, "。", "PUNCT", 3, "punct", "。")]
SENTS = ["傘を干す。", "子どもが職人を呼ぶと、職人は子どもを呼ばなかった。"]
Q = "職人が子どもを呼んだか。"
parse = lambda s, sents=False: {SENTS[1]: ROW, Q: ASK}.get(s, OTHER)  # noqa: E731


def test_bundles_stop_at_another_predicate_and_keep_negation():
    b = R.bundles(ROW)
    assert [x["述語の位置"] for x in b] == [5, 11]
    assert ("aux", "ない") in R.roled(b[1]) and ("aux", "ない") not in R.roled(b[0])
    assert dict(位置=5, 向き="下", 掛かり方="advcl") in b[1]["接続"]
    assert all(w["位置"] > 6 for w in b[1]["語"])


def test_noun_ending_sentence_has_a_head_bundle_with_grandchild_and_no_extra_predicate():
    b = R.bundles(NOUN)
    assert [x["述語の位置"] for x in b] == [6]
    head = b[0]
    assert ("nsubj", "不足") in R.roled(head) and ("nsubj>nmod", "皿") in R.roled(head)
    assert ("amod", "大きな") in R.roled(head)
    assert "ある" not in R.flat(head) and "だ" not in R.flat(head)


def test_flat_ties_reversed_events_and_roles_split_them():
    res = R.run(parse, dict(記事=1, 文=SENTS), [dict(id="01", q=Q)])
    base = res["条件ごと"][R.CONDS[0][0]]
    r = base["問いごと"][0]
    assert r["回答"] == R.UNMEASURED and r["出発の行"] == 2 and r["候補の数"] == 2
    assert r["首位が同点"][R.MODES[0]] is True
    assert r["首位"][R.MODES[1]] == [11] and r["首位"][R.MODES[2]] == [11]
    assert base["数え"]["首位の違い"][R.DIFF[0]] == ["01"] and base["数え"]["首位の違い"][R.DIFF[1]] == []
    assert "た" not in r["候補"][1]["合った語"]["平ら"] and "職人" in r["候補"][1]["合った語"]["平ら"]


def test_wave_score_stays_close_to_role_count():
    res = R.run(parse, dict(記事=1, 文=SENTS), [dict(id="01", q=Q)])
    assert all(c["数え"]["波と役つきのずれの一番大きい値"] < 0.5 for c in res["条件ごと"].values())


def test_rank_gives_same_rank_to_ties():
    assert R.rank([2, 3, 3, 1]) == [3, 1, 1, 4]


def test_wave_only_splitting_a_role_tie_is_counted_apart():
    assert R.top_diff({R.MODES[0]: [1, 2], R.MODES[1]: [1, 2], R.MODES[2]: [2]}) == [R.DIFF[1]]
    assert R.top_diff({R.MODES[0]: [1], R.MODES[1]: [1], R.MODES[2]: [3]}) == [R.DIFF[2]]
    assert R.top_diff({R.MODES[0]: [1], R.MODES[1]: [1], R.MODES[2]: [1]}) == []


def test_negation_is_kept_and_other_form_words_are_dropped():
    b = R.bundles(ROW)
    assert "ない" in R.flat(b[1]) and "た" not in R.flat(b[1])


# 「鉢の縁の色の話を職人が聞く。」（色は孫、縁はひ孫、鉢はその下）
DEEP = [(1, "鉢", "NOUN", 3, "nmod", "鉢"), (2, "の", "ADP", 1, "case", "の"), (3, "縁", "NOUN", 5, "nmod", "縁"), (4, "の", "ADP", 3, "case", "の"),
        (5, "色", "NOUN", 7, "nmod", "色"), (6, "の", "ADP", 5, "case", "の"), (7, "話", "NOUN", 11, "obj", "話"), (8, "を", "ADP", 7, "case", "を"),
        (9, "職人", "NOUN", 11, "nsubj", "職人"), (10, "が", "ADP", 9, "case", "が"), (11, "聞く", "VERB", 0, "ROOT", "聞く"), (12, "。", "PUNCT", 11, "punct", "。")]


def test_depth_free_bundles_keep_far_words_and_still_stop_at_another_predicate():
    shallow, deep = R.bundles(DEEP), R.bundles(DEEP, True)
    assert "縁" not in R.flat(shallow[0]) and R.outside(DEEP, shallow)["束の外"] == 2
    assert ("obj>nmod>nmod>nmod", "鉢") in R.roled(deep[0]) and R.outside(DEEP, deep)["束の外"] == 0
    both = R.bundles(ROW, True)
    assert all(w["位置"] > 6 for w in both[1]["語"]) and R.roled(both[1]) == R.roled(R.bundles(ROW)[1])


def test_four_conditions_are_reported_and_the_existing_one_is_unchanged():
    res = R.run(parse, dict(記事=1, 文=SENTS), [dict(id="01", q=Q)])
    assert res["条件"] == [c[0] for c in R.CONDS] and set(res["既存から首位が動いた問い"]) == set(res["条件"][1:])
    assert res["条件ごと"][R.CONDS[0][0]]["数え"]["出発の行の束の大きさ"]["01"] == [3, 4]
