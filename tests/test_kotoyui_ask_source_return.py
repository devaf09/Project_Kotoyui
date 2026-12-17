"""元の文へ戻る読み直しの診断の道具の形のテスト（解析は手で組んだ語の並び。記事の文は持たない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_ask_source_return_run as R  # noqa: E402

TOKS = {
    "職人が見ると、鉢は縁側にあった。": [(1, "職人", "NOUN", 3, "nsubj", "職人"), (2, "が", "ADP", 1, "case", "が"), (3, "見る", "VERB", 9, "advcl", "見る"), (4, "と", "SCONJ", 3, "mark", "と"),
                              (5, "鉢", "NOUN", 9, "nsubj", "鉢"), (6, "は", "ADP", 5, "case", "は"), (7, "縁側", "NOUN", 9, "obl", "縁側"), (8, "に", "ADP", 7, "case", "に"),
                              (9, "ある", "VERB", 0, "ROOT", "あっ"), (10, "た", "AUX", 9, "aux", "た"), (11, "。", "PUNCT", 9, "punct", "。")],
    "皿を三枚乾かす。": [(1, "皿", "NOUN", 4, "obj", "皿"), (2, "を", "ADP", 1, "case", "を"), (3, "三", "NUM", 4, "advmod", "三枚"), (4, "乾かす", "VERB", 0, "ROOT", "乾かす"), (5, "。", "PUNCT", 4, "punct", "。")],
}
PLAIN = [(1, "傘", "NOUN", 3, "obj", "傘"), (2, "を", "ADP", 1, "case", "を"), (3, "干す", "VERB", 0, "ROOT", "干す"), (4, "。", "PUNCT", 3, "punct", "。")]
parse = lambda s, sents=False: TOKS.get(s, PLAIN)  # noqa: E731
SENTS = ["傘を干す。", "職人が見ると、鉢は縁側にあった。", "皿を三枚乾かす。", "本を干す。"]


def test_fixed_names_and_opened_rows_are_nested():
    assert R.ARMS == ("読みだけ", "控えだけ", "元の行へ戻る", "前後も読む") and R.SPAN == 1 and R.UNMEASURED == "未測定"
    assert R.opened(4, 1) == {"読みだけ": [1], "控えだけ": [1], "元の行へ戻る": [1], "前後も読む": [1, 2]} and R.opened(4, 3)["前後も読む"] == [3, 2, 4]
    assert R.around(6, 6) == [5] and R.row_of("2858.1.1.4") == 4
    assert R.chapters(SENTS) == [dict(章=1, 段落=[dict(番号=1, 文=SENTS)])]


def test_reread_recovers_second_predicate_and_link_that_reading_drops():
    r = R.reread(2, SENTS[1], parse)
    assert r["読み"]["主な述語"] == "ある" and r["読み"]["先"] == "縁側" and r["数え"]["控えの述語"] == 2
    assert r["述語の間の掛かり"] == [dict(位置=3, 原形="見る", 掛かり先の位置=9, 掛かり先="ある", 掛かり先の品詞="VERB", 掛かり方="advcl", 繋ぎの語=["と"])]
    n = R.reread(3, SENTS[2], parse)
    assert n["数の語"] == [dict(位置=3, 表の形="三枚", 掛かり先の位置=4, 掛かり先="乾かす", 掛かり方="advmod")] and n["数え"]["述語の間の掛かり"] == 0


def test_run_positions_match_and_answers_stay_unmeasured():
    res = R.run(parse, dict(記事=7, 文=SENTS), [dict(id="01", q="鉢は縁側にあった？"), dict(id="02", q="皿を何枚乾かす？")])
    assert res["位置の照合"] == dict(一致=4, 全部=4, 索引の数=4) and res["数え"]["回答"] == {"01": "未測定", "02": "未測定"} and res["数え"]["反復"] == 0
    assert res["数え"]["出発の行"]["01"]["文字の二つ組"] == 2 and res["数え"]["出発の行"]["02"]["文字の二つ組"] == 3
    q1 = res["問いごと"][0]["方式"]["文字の二つ組"]
    assert q1["開く行"]["前後も読む"] == [2, 1, 3] and q1["読みだけの読み"]["主な述語"] == "ある" and q1["控えだけの数え"]["控えの述語"] == 2 and q1["出発が中身でない行"] is False
    assert q1["読み直しの数え"]["元の行へ戻る"]["控えの述語"] == 2 and q1["読み直しの数え"]["前後も読む"]["控えの述語"] == 4 and q1["読み直しの数え"]["前後も読む"]["数の語"] == 1
    assert res["出発ごとの開く行"][4]["前後も読む"] == [4, 3] and "key" not in " ".join(res.keys())


def test_filled_counts_not_done_as_a_clue_only_with_a_main_predicate():
    assert R.filled(dict(物="皿", 先=None, 元=None, 実行=False, 主な述語="乾かす")) == 3
    assert R.filled(dict(物=None, 先=None, 元=None, 実行=False, 主な述語=None)) == 0
    assert R.filled(dict(物="皿", 先="縁側", 元=None, 実行=True, 主な述語="置く")) == 4


def test_number_words_keep_the_position_of_their_head():
    toks = [(1, "三", "NUM", 2, "nummod", "三"), (2, "日", "NOUN", 6, "obl", "日"), (3, "五", "NUM", 4, "nummod", "五"), (4, "日", "NOUN", 6, "obl", "日"), (5, "皿", "NOUN", 6, "obj", "皿"), (6, "干す", "VERB", 0, "ROOT", "干す")]
    _, nums, deps = R.arcs(toks)
    assert [(d["表の形"], d["掛かり方"]) for d in deps] == [("日", "obl"), ("日", "obl"), ("皿", "obj")]
    assert [(n["表の形"], n["掛かり先の位置"], n["掛かり先"]) for n in nums] == [("三", 2, "日"), ("五", 4, "日")]


def test_adverb_on_predicate_is_kept_by_reparse_and_outside_rows_are_flagged_not_removed():
    toks = [(1, "明日", "ADV", 3, "advmod", "明日"), (2, "皿", "NOUN", 3, "obj", "皿"), (3, "干す", "VERB", 0, "ROOT", "干す"), (4, "。", "PUNCT", 3, "punct", "。")]
    _, _, deps = R.arcs(toks)
    assert dict(位置=1, 表の形="明日", 品詞="ADV", 掛かり先の位置=3, 掛かり先="干す", 掛かり方="advmod") in deps and all(d["品詞"] != "PUNCT" for d in deps)
    res = R.run(parse, {"記事": 7, "文": SENTS, "中身でない行": [3]}, [dict(id="02", q="皿を何枚乾かす？")])
    assert res["文の数"] == 4 and res["中身でない行"] == [3] and ["02", "文字の二つ組"] in res["数え"]["中身でない行が出発に成った問い"]


def test_all_arcs_keep_the_subject_of_a_sentence_that_ends_in_a_noun():
    toks = [(1, "皿", "NOUN", 3, "nmod", "皿"), (2, "の", "ADP", 1, "case", "の"), (3, "不足", "NOUN", 6, "nsubj", "不足"), (4, "は", "ADP", 3, "case", "は"),
            (5, "大きな", "ADJ", 6, "amod", "大きな"), (6, "問題", "NOUN", 0, "ROOT", "問題"), (7, "だ", "AUX", 6, "cop", "だ"), (8, "。", "PUNCT", 6, "punct", "。")]
    _, _, deps = R.arcs(toks)
    assert deps == []
    every = R.all_arcs(toks)
    assert len(every) == 7
    assert dict(位置=3, 表の形="不足", 品詞="NOUN", 掛かり先の位置=6, 掛かり方="nsubj") in every
    assert "語の掛かりの全部" in R.BACK_KEYS
