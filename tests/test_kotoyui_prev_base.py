"""前の行の候補の接続 v0.1（tools/kotoyui_prev_base_core.py）と比較の道具の確かめ（GiNZA の出力を写した語の並び、架空の語）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import kotoyui_prev_base_core as PB  # noqa: E402
import kotoyui_prev_base_run as R  # noqa: E402
import kotoyui_word_base_run as WR  # noqa: E402
from test_kotoyui_base_candidate import S as S2  # noqa: E402
from test_kotoyui_word_base import S as S1  # noqa: E402

S = dict(S1, **S2)
DAY1 = {"初日の行": ['丙は中にある。'], "台本の聞き返し": '何の中？', "返事": {"E": ['表の中です。'], "C": ['うん。']}, "翌日": []}


def parse(s, sents=False):
    assert not sents
    return [tuple(x) for x in S[s]]


def test_question_shapes():
    assert PB.question([], "中") == "何の中？"
    assert PB.question(["丙"], "中") == "丙の中？"
    assert PB.question(["丙", "丁"], "中") == "丙と丁のどちらの中？"
    assert PB.question(["丙", "丁", "戊"], "中") == "丙、丁、戊のどれの中？"


def test_only_experienced_group_changes_and_states_untouched(tmp_path):
    WR.run(DAY1, parse, str(tmp_path))
    spec = {"翌日": [{"名": "並列", "行": ['丙と丁を開けてください。', '丁は中にある。'], "問い": '丁はどこ？'},
                     {"名": "前の行なし", "行": ['丁は中にある。'], "問い": '丁はどこ？'},
                     {"名": "明示", "行": ['丙と丁を開けてください。', '丁は裏の中にある。'], "問い": '丁はどこ？'}]}
    res = R.run(spec, parse, str(tmp_path))
    by = {r["名"]: r["群ごと"] for r in res["翌日"]}
    assert res["状態"]["書き換えなし"]
    assert by["並列"]["E"]["なし"]["返事"] == "何の中？" and by["並列"]["E"]["あり"]["返事"] == "丁と丙のどちらの中？"
    assert by["並列"]["E"]["あり"]["種類"] == "保留"
    assert [(c["句"], c["経路"], c["助詞"]) for c in by["並列"]["E"]["あり"]["前の行の候補"]["候補"]] == [("丁", "直接", ["を"]), ("丙", "一段先", ["と"])]
    for g in ("P", "C"):
        assert by["並列"][g]["なし"]["返事"] == by["並列"][g]["あり"]["返事"] == "中"
    assert by["前の行なし"]["E"]["あり"]["返事"] == "何の中？"
    assert by["明示"]["E"]["あり"]["返事"] == by["明示"]["E"]["なし"]["返事"] == "裏の中"
    assert res["別の欄"] == dict(Eだけで変わった例=["並列"], 全群で変わった例=[], 変わらなかった例=["前の行なし", "明示"])


S["丁の中です。"] = [(1, '丁', 'NOUN', 3, 'nmod', '丁'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, '中', 'NOUN', 0, 'ROOT', '中'), (4, 'です', 'AUX', 3, 'cop', 'です'), (5, '。', 'PUNCT', 3, 'punct', '。')]


def test_overlap_and_support():
    a = dict(述語="開ける", 係り方="obj", 助詞=["を"], 経路="直接")
    b = dict(述語="開ける", 係り方="nmod", 助詞=["と"], 経路="一段先")
    assert PB.overlap(PB.shape(a), PB.shape(a)) == 1 and PB.overlap(PB.shape(a), PB.shape(b)) == 0.25
    recs = [dict(選ばれた=PB.shape(a), 選ばれなかった=[PB.shape(b)])]
    assert PB.support(a, recs) == 0.75 and PB.support(b, recs) == -0.75 and PB.support(a, []) == 0


def test_take_reply_answer_again_and_keep_shapes_only(tmp_path):
    import kotoyui_base_learn_run as LR
    WR.run(DAY1, parse, str(tmp_path))
    spec = {"場面": [{"名": "場面", "行": ['丙と丁を開けてください。', '丁は中にある。'], "問い": '丁はどこ？', "返事": '丁の中です。', "反転の返事": '表の中です。'}],
            "分からない返事": 'うん。',
            "翌日": [{"名": "並列", "行": ['丙と丁を開けてください。', '丁は中にある。'], "問い": '丁はどこ？'},
                     {"名": "明示", "行": ['丁は裏の中にある。'], "問い": '丁はどこ？'}]}
    start = str(tmp_path / "E1.json")
    res = LR.run(spec, parse, start, str(tmp_path / "次"))
    assert res["始めの状態"]["書き換えなし"]
    d1 = {g: rows[0] for g, rows in res["初日"].items()}
    assert d1["経験あり"]["一回目"]["返事"] == "丁と丙のどちらの中？"
    assert (d1["経験あり"]["二回目"]["返事"], d1["経験あり"]["二回目"]["種類"]) == ("丁の中", "回答")
    assert d1["保存なし"]["二回目"]["返事"] == "丁の中" and d1["分からない"]["二回目"]["返事"] == "丁と丙のどちらの中？"
    assert d1["反転"]["二回目"]["返事"] == "表の中"
    kept = {g: s["残した経験"] for g, s in res["状態"].items()}
    assert kept["保存なし"] == [] and kept["分からない"] == []
    assert kept["経験あり"] == [dict(日=2, 語="中", 選ばれた=dict(述語="開ける", 係り方="obj", 助詞="を", 経路="直接"),
                                  選ばれなかった=[dict(述語="開ける", 係り方="nmod", 助詞="と", 経路="一段先")])]
    assert kept["反転"][0]["選ばれた"] is None and len(kept["反転"][0]["選ばれなかった"]) == 2
    assert "丁" not in str(kept) and "丙" not in str(kept)
    day2 = {r["名"]: r["群ごと"] for r in res["翌日"]}
    sup = lambda g: [(c["句"], c["支持"]) for c in day2["並列"][g]["前の行の候補"]["候補"]]  # noqa: E731
    assert sup("経験あり") == [("丁", 0.75), ("丙", -0.75)] and sup("保存なし") == [("丁", 0), ("丙", 0)]
    assert len({day2["並列"][g]["返事"] for g in day2["並列"]}) == 1
    assert all(v["返事"] == "裏の中" for v in day2["明示"].values())


def test_scores_and_choose_modes():
    a = dict(句="甲", 述語="開ける", 係り方="obj", 助詞=["を"], 経路="直接")
    b = dict(句="乙", 述語="開ける", 係り方="nmod", 助詞=["と"], 経路="一段先")
    recs = [dict(選ばれた=PB.shape(a), 選ばれなかった=[PB.shape(b)])]
    assert PB.scores(a, recs) == (0.75, 1.0) and PB.scores(b, recs) == (-0.75, 0.25) and PB.scores(a, []) == (0.0, 0.0)
    cands = [dict(c, 平均差=PB.scores(c, recs)[0], 類似=PB.scores(c, recs)[1]) for c in (a, b)]
    assert [c["句"] for c in PB.choose(cands, recs, PB.ALL)] == ["甲", "乙"]
    assert [c["句"] for c in PB.choose(cands, recs, PB.DIFF)] == ["甲"] and [c["句"] for c in PB.choose(cands, recs, PB.LIKE)] == ["甲"]
    assert [c["句"] for c in PB.choose(cands, [], PB.DIFF)] == ["甲", "乙"]
    neg = [dict(b, 平均差=-0.75, 類似=0.25)]
    assert PB.choose(neg, recs, PB.DIFF) == neg


def test_choose_run_three_modes_and_added_group(tmp_path):
    import kotoyui_base_choose_run as CR
    import kotoyui_base_learn_run as LR
    WR.run(DAY1, parse, str(tmp_path))
    scene = {"名": "場面", "行": ['丙と丁を開けてください。', '丁は中にある。'], "問い": '丁はどこ？', "返事": '丁の中です。', "反転の返事": '表の中です。'}
    LR.run({"場面": [scene], "分からない返事": 'うん。', "翌日": []}, parse, str(tmp_path / "E1.json"), str(tmp_path / "次"))
    spec = {"追加の場面": [{k: scene[k] for k in ("名", "行", "問い", "返事")}],
            "翌日": [{"名": "並列", "行": ['丙と丁を開けてください。', '丁は中にある。'], "問い": '丁はどこ？'},
                     {"名": "明示", "行": ['丁は裏の中にある。'], "問い": '丁はどこ？'}]}
    res = CR.run(spec, parse, str(tmp_path / "次"), str(tmp_path / "足"))
    assert res["読んだ状態"]["書き換えなし"]
    assert res["足した状態"]["追加の場面"][0]["二回目"] == ["丁の中", "回答"]
    assert {g: len(v) for g, v in res["残した経験"].items()} == {"経験あり": 1, "反転": 1, "保存なし": 0, CR.MORE: 2}
    by = {r["名"]: r["群ごと"] for r in res["翌日"]}
    got = {g: {m: by["並列"][g][m]["返事"] for m in CR.MODES} for g in by["並列"]}
    assert got["経験あり"] == {"全部": "丁と丙のどちらの中？", "平均差": "丁の中？", "類似": "丁の中？"}
    assert set(got["保存なし"].values()) == {"丁と丙のどちらの中？"}
    assert set(got["反転"].values()) == {"丁と丙のどちらの中？"}
    assert all(by["並列"][g][m]["種類"] == "保留" for g in by["並列"] for m in CR.MODES)
    assert all(by["明示"][g][m]["返事"] == "裏の中" for g in by["明示"] for m in CR.MODES)


def test_after_line_reads_without_changing_state(tmp_path):
    import kotoyui_after_line_run as AL
    WR.run(DAY1, parse, str(tmp_path))
    res = AL.run({"例": [{"名": "補い", "行": ['丁は中にある。', '丁の中です。']}], "比べる問い": '丁はどこ？'}, parse, str(tmp_path))
    assert res["読んだ状態"]["書き換えなし"]
    per = res["例"][0]["群ごと"]
    e1, e2 = per["E"]["行ごと"]
    assert e1["入口"]["持ち越しが変わった"] is False and e1["入口"]["経験の読み出しで状態が変わった"] is False
    assert e1["読み取り"]["不足"] == ["中"] and e2["読み取り"]["基準を要る語の出方"] == [dict(語="中", 基準="丁")]
    assert per["P"]["行ごと"][0]["読み取り"]["不足"] == [] and per["P"]["覚えている語"] == []
    assert per["E"]["比べる問い"]["語の性質"]["返事"] == "何の中？" and per["P"]["比べる問い"]["語の性質"]["返事"] == "中"


S['丙は裏の中にある。'] = [(1, '丙', 'NOUN', 7, 'nsubj', '丙'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, '裏', 'NOUN', 5, 'nmod', '裏'), (4, 'の', 'ADP', 3, 'case', 'の'), (5, '中', 'NOUN', 7, 'obl', '中'), (6, 'に', 'ADP', 5, 'case', 'に'), (7, 'ある', 'VERB', 0, 'ROOT', 'ある'), (8, '。', 'PUNCT', 7, 'punct', '。')]


def test_open_question_put_attach_chance_and_no_repeat(tmp_path):
    import kotoyui_open_question_run as OR
    WR.run(DAY1, parse, str(tmp_path))
    X, M = '丁は中にある。', OR.MARK
    spec = {"例": [{"名": "尋ねて解消", "入力": [X, M, '表の中です。', M]},
                   {"名": "先に補い", "入力": [X, '表の中です。', M]},
                   {"名": "来ない", "入力": [X, M, 'うん。', M]},
                   {"名": "別の物", "入力": [X, '丙は裏の中にある。', M]},
                   {"名": "明示", "入力": ['丁は裏の中にある。', M]}],
            "比べる問い": '丁はどこ？'}
    res = OR.run(spec, parse, str(tmp_path))
    assert res["読んだ状態"]["書き換えなし"]
    by = {r["名"]: r["群ごと"] for r in res["例"]}
    moves = lambda name, g: [(s["動き"], s["発話"]) for s in by[name][g]["あり"]["経過"] if s["入力"] == M]  # noqa: E731
    final = lambda name, g, m: (by[name][g][m]["比べる問い"]["返事"], by[name][g][m]["比べる問い"]["種類"])  # noqa: E731
    assert moves("尋ねて解消", "E") == [("発話", "何の中？"), ("黙る", None)] and final("尋ねて解消", "E", "あり") == ("表の中", "回答")
    assert moves("先に補い", "E") == [("黙る", None)] and final("先に補い", "E", "あり") == ("表の中", "回答")
    assert moves("来ない", "E") == [("発話", "何の中？"), ("待つ", None)] and final("来ない", "E", "あり") == ("分かりません", "保留")
    assert moves("別の物", "E") == [("発話", "何の中？")] and final("別の物", "E", "あり") == ("分かりません", "保留")
    assert moves("明示", "E") == [("黙る", None)] and final("明示", "E", "あり") == ("裏の中", "回答")
    for name in by:
        assert all(m == ("黙る", None) for m in moves(name, "P"))
        assert final(name, "P", "あり") == final(name, "P", "なし")
    assert final("先に補い", "E", "なし") == ("何の中？", "保留")
    first = by["尋ねて解消"]["E"]["あり"]["経過"][0]["開いた問い"]
    assert first == [dict(対象="丁", 行=1, 語="中", 候補=[], 尋ねた=None, 解消=None)]


S["丙の中です。"] = [(1, '丙', 'NOUN', 3, 'nmod', '丙'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, '中', 'NOUN', 0, 'ROOT', '中'), (4, 'です', 'AUX', 3, 'cop', 'です'), (5, '。', 'PUNCT', 3, 'punct', '。')]


def test_open_relation_keeps_shapes_and_moves_support_next_day(tmp_path):
    import kotoyui_open_question_core as OQ
    import kotoyui_open_relation_run as RR
    WR.run(DAY1, parse, str(tmp_path))
    start, M = os.path.join(str(tmp_path), "E1.json"), RR.MARK
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    spec = {"初日": {"行": lines, "返事": {"E": '丁の中です。', "C": '丁の中です。', "R": '丙の中です。'}, "確かめの問い": '丁はどこ？'},
            "翌日": [{"名": "同じ形", "入力": lines + [M]}, {"名": "前の行なし", "入力": ['丁は中にある。', M]}]}
    res = RR.run(spec, parse, start, os.path.join(str(tmp_path), "rel"))
    assert res["始めの状態"]["書き換えなし"] and res["翌日の後も状態は同じ"]
    assert all(v["成立"] for v in res["初日"].values())
    assert res["初日"]["E"]["経過"][2]["発話"] == "丁は、丁と丙のどちらの中？"
    assert (res["初日"]["E"]["確かめ"]["返事"], res["初日"]["R"]["確かめ"]["返事"]) == ("丁の中", "丙の中")
    kept = {g: len(s["残した経験"]) for g, s in res["状態"].items()}
    assert kept == dict(P=0, E=1, C=0, R=1)
    assert "句" not in json_text(res["状態"]["E"]["残した経験"])
    by = {r["名"]: r["群ごと"] for r in res["翌日"]}
    sup = lambda g: {c["句"]: c["支持"] for c in by["同じ形"][g][-1]["開いた問い"][0]["候補と支持"]}  # noqa: E731
    assert sup("P") == sup("C") == {"丁": 0, "丙": 0}
    assert sup("E") == {"丁": 0.75, "丙": -0.75} and sup("R") == {"丁": -0.75, "丙": 0.75}
    assert len({by["同じ形"][g][-1]["発話"] for g in "PECR"}) == 1
    assert all(by["前の行なし"][g][-1]["発話"] == "丁は、何の中？" for g in "PECR")
    assert OQ.same("甲乙", "乙") and not OQ.same("甲", "乙")


def json_text(x):
    import json
    return json.dumps(x, ensure_ascii=False)


def test_open_relation_more_adds_days_and_opposite_branch(tmp_path):
    import kotoyui_open_relation_more_run as MR
    import kotoyui_open_relation_run as RR
    WR.run(DAY1, parse, str(tmp_path))
    M = RR.MARK
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"追加": [{"名": "二", "行": lines, "返事": '丁の中です。'}, {"名": "三", "行": lines, "返事": '丁の中です。', "反対の返事": '丙の中です。'}],
            "翌日": [{"名": "同じ形", "入力": lines + [M]}, {"名": "明示", "入力": ['丁は裏の中にある。', M]}]}
    start = os.path.join(str(tmp_path), "rel", "E.json")
    res = MR.run(spec, parse, start, os.path.join(str(tmp_path), "more"))
    assert res["始めの状態"]["書き換えなし"] and res["翌日の後も状態は同じ"]
    assert res["順"] == ["始め", "二の後", "三の後", "三反対の後"]
    assert {n: s["経験の数"] for n, s in res["状態"].items()} == {"始め": 1, "二の後": 2, "三の後": 3, "三反対の後": 3}
    assert all(v["成立"] for v in res["場面"].values())
    by = {r["名"]: r for r in res["翌日"]}
    sup = lambda n: {c["句"]: c["支持"] for c in [s for s in by["同じ形"]["状態ごと"][n] if s["入力"] == "行"][-1]["開いた問い"][0]["候補と支持"]}  # noqa: E731
    assert sup("始め") == {"丁": 0.75, "丙": -0.75} and sup("三の後") == {"丁": 2.25, "丙": -2.25}
    assert sup("三反対の後") == {"丁": 0.75, "丙": -0.75}
    assert by["同じ形"]["重複の計算値"][3] == [[dict(句="丁", 支持=2.25), dict(句="丙", 支持=-2.25)]]
    assert all(by["明示"]["状態ごと"][n][-1]["動き"] == "黙る" for n in res["順"])


S["丙は表の中です。"] = [(1, '丙', 'NOUN', 5, 'nsubj', '丙'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, '表', 'NOUN', 5, 'nmod', '表'), (4, 'の', 'ADP', 3, 'case', 'の'), (5, '中', 'NOUN', 0, 'ROOT', '中'), (6, 'です', 'AUX', 5, 'cop', 'です'), (7, '。', 'PUNCT', 5, 'punct', '。')]


def test_open_subject_attaches_only_without_other_subject(tmp_path):
    import kotoyui_open_relation_run as RR
    import kotoyui_open_subject_run as SR
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"例": [{"名": "主語なし", "行": ['丁は中にある。'], "返事": ['表の中です。']},
                   {"名": "別の主語", "行": ['丁は中にある。'], "返事": ['丙は表の中です。']}], "確かめの問い": '丁はどこ？'}
    res = SR.run(spec, parse, os.path.join(str(tmp_path), "rel", "E.json"))
    assert res["始めの状態"]["書き換えなし"]
    by = {r["名"]: r for r in res["例"]}
    assert by["主語なし"]["成立"] and by["主語なし"]["経過"][1]["発話"] == "丁は、何の中？"
    assert (by["主語なし"]["確かめ"]["返事"], by["主語なし"]["確かめ"]["種類"]) == ("表の中", "回答")
    assert (by["別の主語"]["確かめ"]["返事"], by["別の主語"]["確かめ"]["種類"]) == ("分かりません", "保留")
    assert by["主語なし"]["増えた経験"] == [] and by["別の主語"]["増えた経験"] == []


S["甲乙の中です。"] = [(1, '甲', 'NOUN', 2, 'compound', '甲'), (2, '乙', 'NOUN', 4, 'nmod', '乙'), (3, 'の', 'ADP', 2, 'case', 'の'), (4, '中', 'NOUN', 0, 'ROOT', '中'), (5, 'です', 'AUX', 4, 'cop', 'です'), (6, '。', 'PUNCT', 4, 'punct', '。')]
S["古い乙の中です。"] = [(1, '古い', 'ADJ', 2, 'acl', '古い'), (2, '乙', 'NOUN', 4, 'nmod', '乙'), (3, 'の', 'ADP', 2, 'case', 'の'), (4, '中', 'NOUN', 0, 'ROOT', '中'), (5, 'です', 'AUX', 4, 'cop', 'です'), (6, '。', 'PUNCT', 4, 'punct', '。')]


def test_open_phrase_name_uses_compound_only(tmp_path):
    import kotoyui_open_question_core as OQ
    import kotoyui_open_relation_run as RR
    import kotoyui_open_subject_run as SR
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"例": [{"名": "複合", "行": ['丁は中にある。'], "返事": ['甲乙の中です。']},
                   {"名": "形容", "行": ['丁は中にある。'], "返事": ['古い乙の中です。']},
                   {"名": "別の主語", "行": ['丁は中にある。'], "返事": ['丙は表の中です。']}], "確かめの問い": '丁はどこ？'}
    start = os.path.join(str(tmp_path), "rel", "E.json")
    old, new = (SR.run(spec, parse, start, c) for c in (OQ.NAME2, OQ.NAME3))
    ans = lambda res: {r["名"]: r["確かめ"]["返事"] for r in res["例"]}  # noqa: E731
    assert ans(old) == {"複合": "乙の中", "形容": "乙の中", "別の主語": "分かりません"}
    assert ans(new) == {"複合": "甲乙の中", "形容": "乙の中", "別の主語": "分かりません"}
    assert [r["成立"] for r in new["例"]] == [r["成立"] for r in old["例"]]


S["丁の話に戻ります。"] = [(1, '丁', 'NOUN', 3, 'nmod', '丁'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, '話', 'NOUN', 4, 'obl', '話'), (4, '戻る', 'VERB', 0, 'ROOT', '戻り'), (5, 'ます', 'AUX', 4, 'aux', 'ます'), (6, '。', 'PUNCT', 4, 'punct', '。')]


def test_open_topic_keeps_wrong_relation_and_next_day(tmp_path):
    import kotoyui_open_relation_run as RR
    import kotoyui_open_subject_run as SR
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"例": [{"名": "話題の後", "行": lines, "返事": ['丁の話に戻ります。', '丁の中です。'], "保存を切る写しも": True}],
            "確かめの問い": '丁はどこ？', "翌日": {"名": "同じ形", "入力": lines + [RR.MARK]}}
    res = SR.run(spec, parse, os.path.join(str(tmp_path), "rel", "E.json"))
    by = {r["名"]: r for r in res["例"]}
    assert list(by) == ["話題の後", "話題の後・保存なし", "始め"]
    assert len(by["話題の後"]["増えた経験"]) == 1 and by["話題の後・保存なし"]["増えた経験"] == []
    assert by["話題の後"]["確かめ"]["返事"] == "丁の中"
    sup = lambda n: {c["句"]: c["支持"] for c in [s for s in by[n]["翌日"] if s["入力"] == "行"][-1]["開いた問い"][0]["候補と支持"]}  # noqa: E731
    assert sup("始め") == sup("話題の後・保存なし") == {"丁": 0.75, "丙": -0.75}
    assert sup("話題の後") == {"丁": 1.5, "丙": -1.5}
    assert by["話題の後"]["翌日"][-1]["発話"] == by["始め"]["翌日"][-1]["発話"]


S["丙の話に戻ります。"] = [(1, '丙', 'NOUN', 3, 'nmod', '丙'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, '話', 'NOUN', 4, 'obl', '話'), (4, '戻る', 'VERB', 0, 'ROOT', '戻り'), (5, 'ます', 'AUX', 4, 'aux', 'ます'), (6, '。', 'PUNCT', 4, 'punct', '。')]


def test_topic_bind_cores_a_b_c(tmp_path):
    import kotoyui_open_question_core as OQ
    import kotoyui_open_relation_run as RR
    import kotoyui_open_subject_run as SR
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"例": [{"名": "同じ話題", "行": ['丁は中にある。'], "返事": ['丁の話に戻ります。', '表の中です。']},
                   {"名": "別の話題", "行": ['丁は中にある。'], "返事": ['丙の話に戻ります。', '表の中です。']},
                   {"名": "話題なし", "行": ['丁は中にある。'], "返事": ['表の中です。']},
                   {"名": "明示", "行": ['丁は中にある。'], "返事": ['丙の話に戻ります。', '丙は表の中です。']}], "確かめの問い": '丁はどこ？'}
    start = os.path.join(str(tmp_path), "rel", "E.json")
    ans = {c: {r["名"]: r["確かめ"]["返事"] for r in SR.run(spec, parse, start, c)["例"]} for c in (OQ.NAME2, OQ.NAME_B, OQ.NAME_C)}
    assert ans[OQ.NAME2] == {"同じ話題": "表の中", "別の話題": "表の中", "話題なし": "表の中", "明示": "分かりません"}
    assert ans[OQ.NAME_B] == {"同じ話題": "分かりません", "別の話題": "分かりません", "話題なし": "表の中", "明示": "分かりません"}
    assert ans[OQ.NAME_C] == {"同じ話題": "表の中", "別の話題": "分かりません", "話題なし": "表の中", "明示": "分かりません"}
    res = SR.run(spec, parse, start, OQ.NAME_C)
    why = [s for s in res["例"][1]["経過"] if s["入力"] == "行"][-1]["開いた問い"][0]["結びの判断"]
    assert why == [dict(行=3, 当てる=False, 話題の候補=[dict(行=2, 候補=["話", "丙"])], 見た行=2)]


S["丙から丁に話を移します。"] = [(1, '丙', 'NOUN', 7, 'obl', '丙'), (2, 'から', 'ADP', 1, 'case', 'から'), (3, '丁', 'NOUN', 7, 'obl', '丁'), (4, 'に', 'ADP', 3, 'case', 'に'), (5, '話', 'NOUN', 7, 'obj', '話'), (6, 'を', 'ADP', 5, 'case', 'を'), (7, '移す', 'VERB', 0, 'ROOT', '移し'), (8, 'ます', 'AUX', 7, 'aux', 'ます'), (9, '。', 'PUNCT', 7, 'punct', '。')]
S["丁は表の中です。"] = [(1, '丁', 'NOUN', 5, 'nsubj', '丁'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, '表', 'NOUN', 5, 'nmod', '表'), (4, 'の', 'ADP', 3, 'case', 'の'), (5, '中', 'NOUN', 0, 'ROOT', '中'), (6, 'です', 'AUX', 5, 'cop', 'です'), (7, '。', 'PUNCT', 5, 'punct', '。')]


def test_role_readout_matches_named_to_topic_roles(tmp_path):
    import kotoyui_open_relation_run as RR
    import kotoyui_role_readout_run as RO
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"行": lines, "例": [{"名": "対象", "間の行": ['丙から丁に話を移します。'], "明示": '丁は表の中です。'},
                                {"名": "別の物", "間の行": ['丙から丁に話を移します。'], "明示": '丙は表の中です。'}]}
    res = RO.run(spec, parse, os.path.join(str(tmp_path), "rel", "E.json"))
    assert res["始めの状態"]["書き換えなし"]
    by = {r["名"]: r for r in res["例"]}
    pick = lambda n: [(c["句"], c["助詞"], c["出現順"]) for c in by[n]["対応"]]  # noqa: E731
    assert pick("対象") == [("丁", ["に"], 3)] and pick("別の物") == [("丙", ["から"], 1)]
    assert by["対象"]["元の問いの対象と同じ"] == [True] and by["別の物"]["元の問いの対象と同じ"] == [False]
    assert by["対象"]["読んだ後の開いた問い"][0]["解消"]["基準"] == "表"
    assert by["別の物"]["読んだ後の開いた問い"][0]["解消"] is None


S["丁から丙に話を移します。"] = [(1, '丁', 'NOUN', 7, 'obl', '丁'), (2, 'から', 'ADP', 1, 'case', 'から'), (3, '丙', 'NOUN', 7, 'obl', '丙'), (4, 'に', 'ADP', 3, 'case', 'に'), (5, '話', 'NOUN', 7, 'obj', '話'), (6, 'を', 'ADP', 5, 'case', 'を'), (7, '移す', 'VERB', 0, 'ROOT', '移し'), (8, 'ます', 'AUX', 7, 'aux', 'ます'), (9, '。', 'PUNCT', 7, 'punct', '。')]
S["丙はどこ？"] = [(1, '丙', 'NOUN', 3, 'nsubj', '丙'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, 'どこ', 'PRON', 0, 'ROOT', 'どこ'), (4, '?', 'PUNCT', 3, 'punct', '？')]
S["今のは丁のことです。"] = [(1, '今', 'NOUN', 6, 'nsubj', '今'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, 'は', 'ADP', 1, 'case', 'は'), (4, '丁', 'NOUN', 6, 'nmod', '丁'), (5, 'の', 'ADP', 4, 'case', 'の'), (6, 'こと', 'NOUN', 0, 'ROOT', 'こと'), (7, 'です', 'AUX', 6, 'cop', 'です'), (8, '。', 'PUNCT', 6, 'punct', '。')]


def test_elision_after_topic_move_reads_supported_names(tmp_path):
    import kotoyui_elision_run as EL
    import kotoyui_open_relation_run as RR
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"前の行": ['丙と丁を開けてください。'], "確かめの問い": ['丁はどこ？', '丙はどこ？'],
            "例": [{"名": "丁・先", "元の問い": '丁は中にある。', "間の行": ['丙から丁に話を移します。'], "省略": '表の中です。', "補い": '今のは丁のことです。'},
                   {"名": "丙・元", "元の問い": '丙は中にある。', "間の行": ['丙から丁に話を移します。'], "省略": '表の中です。'},
                   {"名": "丁・話なし", "元の問い": '丁は中にある。', "間の行": [], "省略": '表の中です。'}]}
    start = os.path.join(str(tmp_path), "rel", "E.json")
    res = EL.run(spec, parse, start)
    assert res["始めの状態"]["書き換えなし"] and res["名の組"] == ['丁', '丙']
    by = {r["名"]: r for r in res["例"]}
    assert all(r["成立"] for r in res["例"])
    assert [by[n]["元の問い"]["解消"]["基準"] for n in by] == ["表", "表", "表"]
    assert by["丁・先"]["支持した名"] == "両方" and by["丁・先"]["根拠行"] == 3
    assert by["丙・元"]["支持した名"] == "両方"
    assert by["丁・話なし"]["支持した名"] == "不明" and by["丁・話なし"]["根拠行"] is None
    assert by["丁・先"]["確かめ"][0]["返事"] == "表の中" and by["丁・先"]["確かめ"][1]["答え直し"] is None
    assert by["丁・先"]["補い"]["変わった"] is False and by["丙・元"]["補い"] is None
    assert len(by["丁・先"]["増えた経験"]) == 1


def test_answer_again_gate_uses_only_matching_subject(tmp_path):
    import kotoyui_elision_run as EL
    import kotoyui_open_question_core as OQ
    import kotoyui_open_relation_run as RR
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"前の行": ['丙と丁を開けてください。'], "確かめの問い": ['丁はどこ？', '丙はどこ？'],
            "例": [{"名": "丁・先", "元の問い": '丁は中にある。', "間の行": ['丙から丁に話を移します。'], "省略": '表の中です。'},
                   {"名": "丁・対照", "元の問い": '丁は中にある。', "間の行": [], "省略": '表の中です。'}]}
    start = os.path.join(str(tmp_path), "rel", "E.json")
    res = EL.run(spec, parse, start, gate=True)
    for r in res["例"]:
        c, g = r["確かめ_核ごと"][OQ.NAME_C], r["確かめ_核ごと"][OQ.NAME_CG]
        assert [a["最終回答"] for a in c] == [a["返事"] for a in r["確かめ"]]
        assert g[0]["経路"] == "答え直し" and g[0]["最終回答"] == "表の中" and g[0]["照合"]["照合"] == "通った"
        assert g[0]["根拠行"]["元の行"] == 2
        if c[1]["経路"] == "答え直し":
            assert g[1]["経路"] == "照合で除き、語の性質の核のまま" and g[1]["最終回答"] != "表の中"
        else:
            assert g[1]["経路"] == c[1]["経路"] and g[1]["最終回答"] == c[1]["最終回答"]
    assert res["例"][0]["確かめ_核ごと"][OQ.NAME_C][1]["経路"] != "答え直し"


def test_elision_raw_keeps_loop_reply_before_answer_again(tmp_path):
    import kotoyui_elision_run as EL
    import kotoyui_open_relation_run as RR
    WR.run(DAY1, parse, str(tmp_path))
    lines = ['丙と丁を開けてください。', '丁は中にある。']
    RR.run({"初日": {"行": lines, "返事": {"E": '丁の中です。'}, "確かめの問い": '丁はどこ？'}, "翌日": []},
           parse, os.path.join(str(tmp_path), "E1.json"), os.path.join(str(tmp_path), "rel"))
    spec = {"前の行": ['丙と丁を開けてください。'], "確かめの問い": ['丁はどこ？', '丙はどこ？'],
            "例": [{"名": "丁・先", "元の問い": '丁は中にある。', "間の行": ['丙から丁に話を移します。'], "省略": '表の中です。'}]}
    start = os.path.join(str(tmp_path), "rel", "E.json")
    plain = EL.run(spec, parse, start)
    res = EL.run(spec, parse, start, raw=True)
    r = res["例"][0]
    assert [a["返事"] for a in r["確かめ"]] == [a["返事"] for a in plain["例"][0]["確かめ"]]
    assert r["間の行の解析"] == [parse('丙から丁に話を移します。')]
    first = r["確かめ"][0]["記録"]
    assert first["語の性質の使用"]["行"] == 2 and first["答え直し"]["元の行"] == 2
    assert set(first) == set(EL.RAW) | {"問いの解析"}
