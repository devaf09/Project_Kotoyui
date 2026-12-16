"""返事のどこまでを残すかの診断の道具の形のテスト（空の解析と、手で組んだ語だけ。本物の解析器は使わない）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_reply_scope_run as T  # noqa: E402
from test_kotoyui_ask_reply_time import empty, fake  # noqa: E402


def tok(no, word, pos, head, dep):
    return (no, word, pos, head, dep, word)


def test_material_fixed():
    words = [w for _, exp in T.REPLIES.values() for w in exp]
    assert len(T.REPLIES) == 12 and len(words) == 12 and words.count("朝") == 9 and words.count("夕方") == 3
    assert sum(1 for want, _ in T.REPLIES.values() if want) == 5 and set(T.NEW) < set(T.REPLIES)


def test_gather_depths_on_hand_made_tokens():
    # a(根) ← b(cop) ← c(fixed)、a ← d(aux)
    toks = [tok(1, "a", "NOUN", 0, "ROOT"), tok(2, "b", "AUX", 1, "cop"), tok(3, "c", "AUX", 2, "fixed"), tok(4, "d", "AUX", 1, "aux")]
    g = T.gather(toks, "a")
    assert g["根か"] and g["語"]["根の直下（今の欄）"] == ["b", "d"] and g["語"]["時の語の直下"] == ["b", "d"] and g["語"]["一段深く"] == ["b", "c", "d"]
    assert g["節の頭に着いた"] is False and g["語"]["節の頭"] == []
    assert T.gather(toks, "無い語")["見つかった"] is False


def test_grade_counts_recover_and_mix_per_time_word():
    reply = "朝じゃなくて夕方だよ"
    got = dict(語={k: [] for k in T.WAYS})
    got["語"]["一段深く"] = ["朝", "じゃ", "なく", "だ"]
    g = T.grade(reply, "夕方", got)
    assert g["一段深く"]["混線"] == ["なく", "朝"] and g["一段深く"]["材料の取り戻し"] is None and g["時の語の直下"]["混線"] == []
    got["語"]["時の語の直下"] = ["じゃ", "なく"]
    a = T.grade(reply, "朝", got)
    assert a["時の語の直下"]["材料の取り戻し"] is True and a["時の語の直下"]["混線"] == [] and a["節の頭"]["材料の取り戻し"] is False


def test_run_with_fake_parse_keeps_shape():
    res = T.run(fake({}), empty)
    assert set(res["返事"]) == set(T.REPLIES) and res["数え"]["止まった"] == [] and T.lines_of(res)
    assert res["数え"]["時の語"] == 12 and res["数え"]["要る言葉の在る時の語"] == 8 and res["数え"]["時の語が二つの返事の時の語"] == 4
