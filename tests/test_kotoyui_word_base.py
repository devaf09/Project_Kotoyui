"""語の性質の経験 v0.1（tools/kotoyui_word_base_core.py）と P/E/C の道具の確かめ（GiNZA の出力を写した語の並び、架空の語）。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import kotoyui_bot as B  # noqa: E402
import kotoyui_word_base_core as W  # noqa: E402
import kotoyui_word_base_run as R  # noqa: E402

S = {
    '丙は中にある。': [(1, '丙', 'NOUN', 5, 'nsubj', '丙'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, '中', 'NOUN', 5, 'obl', '中'), (4, 'に', 'ADP', 3, 'case', 'に'), (5, 'ある', 'VERB', 0, 'ROOT', 'ある'), (6, '。', 'PUNCT', 5, 'punct', '。')],
    '何の中？': [(1, '何', 'PRON', 3, 'nmod', '何'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, '中', 'NOUN', 0, 'ROOT', '中'), (4, '?', 'PUNCT', 3, 'punct', '？')],
    '表の中です。': [(1, '表', 'NOUN', 3, 'nmod', '表'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, '中', 'NOUN', 0, 'ROOT', '中'), (4, 'です', 'AUX', 3, 'cop', 'です'), (5, '。', 'PUNCT', 3, 'punct', '。')],
    'うん。': [(1, 'うん', 'INTJ', 0, 'ROOT', 'うん'), (2, '。', 'PUNCT', 1, 'punct', '。')],
    '丁は中にある。': [(1, '丁', 'NOUN', 5, 'nsubj', '丁'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, '中', 'NOUN', 5, 'obl', '中'), (4, 'に', 'ADP', 3, 'case', 'に'), (5, 'ある', 'VERB', 0, 'ROOT', 'ある'), (6, '。', 'PUNCT', 5, 'punct', '。')],
    '丁はどこ？': [(1, '丁', 'NOUN', 3, 'nsubj', '丁'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, 'どこ', 'PRON', 0, 'ROOT', 'どこ'), (4, '?', 'PUNCT', 3, 'punct', '？')],
    '中はどこ？': [(1, '中', 'NOUN', 3, 'nsubj', '中'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, 'どこ', 'PRON', 0, 'ROOT', 'どこ'), (4, '?', 'PUNCT', 3, 'punct', '？')],
    '丁は裏の中にある。': [(1, '丁', 'NOUN', 7, 'nsubj', '丁'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, '裏', 'NOUN', 5, 'nmod', '裏'), (4, 'の', 'ADP', 3, 'case', 'の'), (5, '中', 'NOUN', 7, 'obl', '中'), (6, 'に', 'ADP', 5, 'case', 'に'), (7, 'ある', 'VERB', 0, 'ROOT', 'ある'), (8, '。', 'PUNCT', 7, 'punct', '。')],
    '裏の中はどこ？': [(1, '裏', 'NOUN', 3, 'nmod', '裏'), (2, 'の', 'ADP', 1, 'case', 'の'), (3, '中', 'NOUN', 5, 'obl', '中'), (4, 'は', 'ADP', 3, 'case', 'は'), (5, 'どこ', 'PRON', 0, 'ROOT', 'どこ'), (6, '?', 'PUNCT', 5, 'punct', '？')],
    '裏はどこ？': [(1, '裏', 'NOUN', 3, 'nsubj', '裏'), (2, 'は', 'ADP', 1, 'case', 'は'), (3, 'どこ', 'PRON', 0, 'ROOT', 'どこ'), (4, '?', 'PUNCT', 3, 'punct', '？')],
}


def parse(s, sents=False):
    assert not sents
    return [tuple(x) for x in S[s]]


SPEC = {"初日の行": ["丙は中にある。"], "台本の聞き返し": "何の中？", "返事": {"E": ["表の中です。"], "C": ["うん。"]},
        "翌日": [{"名": "1", "行": ["丁は中にある。"], "問い": "丁はどこ？"}, {"名": "2", "行": ["丁は裏の中にある。"], "問い": "丁はどこ？"}]}


def test_asked_word_and_base():
    assert W.asked_word(parse("何の中？")) == "中"
    assert W.based(parse("表の中です。"), "中") == ["表"] and W.based(parse("丙は中にある。"), "中") == [None]


def test_only_the_group_that_got_the_base_asks_back_the_next_day(tmp_path):
    res = R.run(SPEC, parse, str(tmp_path))
    st = res["状態"]
    assert st["E1"]["基準を要る語"] == {"中": [{"日": 1, "行": 2, "基準": "表"}]}
    assert st["P1"]["基準を要る語"] == {} and st["C1"]["基準を要る語"] == {}
    assert [r["記した"] for r in st["C1"]["学びの記録"][0]["記録"]] == [False]
    one, two = (r["群ごと"] for r in res["翌日"])
    assert (one["E"]["返事"], one["E"]["種類"], one["E"]["循環の回答"]) == ("何の中？", "保留", "中")
    assert one["P"]["返事"] == one["C"]["返事"] == "中" and one["P"]["語の性質の使用"] is None
    assert {g: two[g]["返事"] for g in "PEC"} == {g: "裏の中" for g in "PEC"}          # 基準が有れば聞き直さない
    assert res["別の欄"] == dict(保存と再開=True, 状態が群で違う=True, 翌日の返事が群で違う問い=["1"])


def test_the_state_survives_save_and_load(tmp_path):
    bot = B.Bot(parse=parse, core=W.NAME)
    bot.say("丙は中にある。")
    W.scripted_ask(bot, "何の中？")
    bot.say("表の中です。")
    bot.next_day()
    bot.save(str(tmp_path / "s.json"))
    again = B.Bot.load(str(tmp_path / "s.json"), parse=parse)
    again.say("丁は中にある。")
    assert again.ask("丁はどこ？")["返事"] == "何の中？"


def test_compare_runs_each_trial_on_a_fresh_bot_for_each_core():
    import kotoyui_bot_compare_run as C
    spec = {"試行": [{"名": "a", "行": ["丁は中にある。"], "問い": "丁はどこ？"}, {"名": "b", "行": ["丁は裏の中にある。"], "問い": "丁はどこ？"}]}
    res = C.run(spec, parse, ["循環", W.NAME])
    assert res["返事が違う試行"] == []                              # 経験が空なら候補版は直前版と同じ返事
    assert [r["核ごと"]["循環"]["返事"] for r in res["試行"]] == ["中", "裏の中"]


def test_reuse_asks_only_the_next_day_from_the_saved_states_without_writing_them(tmp_path):
    R.run(SPEC, parse, str(tmp_path))
    res = R.reuse({"翌日": SPEC["翌日"][:1]}, parse, str(tmp_path))
    assert res["状態"]["書き換えなし"] is True
    one = res["翌日"][0]["群ごと"]
    assert (one["E"]["返事"], one["P"]["返事"], one["C"]["返事"]) == ("何の中？", "中", "中")


def test_note_run_lists_predicates_and_attached_nouns_per_line():
    import kotoyui_word_base_note_run as NR
    res = NR.run({"対": [{"名": "a", "行": ["丁は中にある。"]}]}, parse)
    assert res["対"][0]["行ごと"][0]["述語"][0]["原形"] == "ある"
