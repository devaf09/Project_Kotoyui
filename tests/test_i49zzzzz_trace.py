"""読み落としの追跡 v0.1 の確かめ（手で書いた語の並び、架空）。印は見るだけで、出力と状態を変えない事。行と候補 ID で段を結べる事。"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_probe as P  # noqa: E402
import i49zzzzz_small_loop as L  # noqa: E402
import i49zzzzz_trace as TR  # noqa: E402
import test_i49zzzzz_small_loop as T  # noqa: E402

F = L.F


def _dump(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, default=str)


def _talk(lines):
    t = F.open_talk(version=F.VERSION9)
    for s in lines:
        t = F.hear(t, s, T.parse)
    return t


def test_the_three_points_never_change_the_answer_or_the_state():
    lines = [s["行"] for s in T.DAY1 if "行" in s][:4]
    plain_t = _talk(lines)
    plain = F.ask(plain_t, T.Q, T.parse)
    with P.watch() as marks:
        seen_t = _talk(lines)
        seen = F.ask(seen_t, T.Q, T.parse)
    assert _dump(plain) == _dump(seen)
    assert _dump(plain_t["波"]["記録"]) == _dump(seen_t["波"]["記録"]) and _dump(plain_t["波"]["保存"]) == _dump(seen_t["波"]["保存"])
    assert (plain_t["波"]["器"].a == seen_t["波"]["器"].a).all() and plain_t["波"]["器"].t == seen_t["波"]["器"].t
    n = P.tally(marks)
    assert n[TR.PT_READ] == {TR.PAIRED: 3, "場所の助詞の名詞が文に無い": 1}
    assert n[TR.PT_KEEP] == {TR.SAVED: 2, TR.AGAIN: 1, TR.IDLE: 1}                 # 4 行目は同じ出どころの引用（既出）
    assert n[TR.PT_ASK] == {TR.HELD: 1}
    assert _dump(L.run([T.DAY1, T.DAY2], T.parse)) == _dump(_watched_run())


def _watched_run():
    with P.watch():
        return L.run([T.DAY1, T.DAY2], T.parse)


def test_one_report_can_be_followed_by_its_line_and_candidate_id():
    with P.watch() as marks:
        L.run([T.DAY1, T.DAY2], T.parse)
    day1, day2 = TR.split(marks)
    a, b, c = TR.follow(day1, 1), TR.follow(day1, 2), TR.follow(day1, 3)
    assert a["読み"] == [TR.PAIRED] and a["保存"] == [TR.SAVED] and len(a["候補"]) == 1
    assert a["候補"][0].split("@")[0] == b["候補"][0].split("@")[0] and a["候補"][0] != b["候補"][0]   # 同じ物、別の場所
    assert a["問いごと"][0]["票に入った"] and not a["問いごと"][0]["根拠に入った"]                        # 1 回目の問いは割れて保留
    assert a["問いごと"][-1]["根拠に入った"] and a["最初に落ちた段"] is None                               # 返事の後は根拠に入る
    assert b["最初に落ちた段"] == TR.STAGES[3] and b["問いごと"][-1]["照合"] == ["一致"]                   # 割れた相手は候補に残るが根拠に成らない
    assert c["保存"] == [TR.IDLE] and c["候補"] == [] and c["最初に落ちた段"] in TR.STAGES[1:3]           # 組に成らない行
    assert TR.follow(day1, 99)["最初に落ちた段"] == TR.STAGES[0]
    idle = [m for m in P.at(day1, TR.PT_KEEP) if m["印"] == TR.IDLE]
    assert all(m["最初の欠け"] for m in idle) and all(m["最初の欠け"] is None for m in P.at(day1, TR.PT_KEEP) if m["印"] != TR.IDLE)
    assert TR.follow(day2, 1)["候補"][0] != a["候補"][0] and a["違和感"] == TR.UNLINKED and a["再読"] == TR.UNLINKED


def test_read_mark_carries_positions_and_the_place_actually_taken():
    with P.watch() as marks:
        _talk(["甲「丙は表に」"])
    m = P.at(marks, TR.PT_READ)[0]
    pair = m["組"][0]
    pred = [p for p in m["述語"] if p["述語の位置"] == pair["述語の位置"]][0]
    place = pred["採った場所"][0]
    assert place["位置"] == pair["場所の位置"] and place["表示"] == "表の台" and set(place["句の範囲"]) <= set(place["表示の範囲"])
    assert any(n["位置"] == pair["物の位置"] and not n["場所として採った"] for n in pred["付いた名詞"])
    assert all({"位置", "係り先の位置", "役割", "助詞", "述語に付いた"} <= set(n) for n in m["文中の名詞"]) and m["読み"] == TR.FIRST
    assert pair["候補"] == TR.cid("丙", "表の台") and len(TR.sign("丙")) == TR.DIGITS


def test_the_question_mark_tells_an_unsaved_report_from_a_candidate_that_did_not_match():
    with P.watch() as marks:
        t = _talk(["甲「丙は表に」", "乙「丙は裏に」"])
        F.ask(t, T.Q2, T.parse)                                         # 保存に無い物を問う
        F.ask(t, T.Q, T.parse)
    miss, hit = P.at(marks, TR.PT_ASK)
    assert miss["印"] == TR.NO_MATCH and {r["照合"] for r in miss["保存した行"]} == {"不一致"} and miss["根拠の行"] == []
    assert hit["印"] == TR.HELD and [r["照合"] for r in hit["保存した行"]] == ["一致", "一致"] and hit["場所の表示の数"] == 2
    assert sorted(c["票の行"] for c in hit["候補"]) == [[1], [2]] and len(hit["問いの物"]) == 1
    assert hit["問いの物"][0]["対象の印"] == hit["候補"][0]["候補"][0].split("@")[0]


def test_v02_follow_sees_a_withdrawn_vote_and_a_line_whose_only_noun_is_the_place():
    T.T.S.setdefault("甲「丙は裏に」", T.T.X._put("甲", "丙", "裏", "台"))
    with P.watch() as marks:
        t = _talk(["甲「丙は表に」", "甲「丙は裏に」"])               # 同じ人が言い直す → 1 行目の票は取り下げ
        F.ask(t, T.Q, T.parse)
    a, b = TR.follow(marks, 1), TR.follow(marks, 2)
    assert a["票を取り下げられた"] and a["取り下げた行"] == [2] and a["最初に落ちた段"] == TR.STAGES[3]
    assert not b["票を取り下げられた"] and b["最初に落ちた段"] is None and TR.UPDATE in b["保存"]
    pred = P.at(marks, TR.PT_READ)[0]["述語"][0]
    assert {"係り先の位置", "係り先への役割"} <= set(pred)
    fake = [dict(点=TR.PT_READ, 印="場所は在るが物の名詞が付かない（文にほかの名詞が無い）", 行=1, 組=[], 文中の名詞=[dict(述語に付いた=True)],
                 述語=[dict(付いた名詞=[dict(場所として採った=True, 話者自身=False)])])]
    assert TR.follow(fake, 1)["最初に落ちた段"] == TR.STAGES[1]       # 場所の名詞しか付かない行は「述語に付いた」で落ちる


def test_v03_tentative_candidate_is_recorded_only_and_never_changes_votes():
    S = T.T.S
    S["表に置いた丙は白い"] = [(1, "表", "NOUN", 3, "obl", "表"), (2, "に", "ADP", 1, "case", "に"), (3, "置く", "VERB", 5, "acl", "置い"),
                        (4, "た", "AUX", 3, "aux", "た"), (5, "丙", "NOUN", 7, "nsubj", "丙"), (6, "は", "ADP", 5, "case", "は"),
                        (7, "白い", "ADJ", 0, "ROOT", "白い"), (8, "。", "PUNCT", 7, "punct", "。")]
    S["丙を表に置いた己は去る"] = [(1, "丙", "NOUN", 5, "obj", "丙"), (2, "を", "ADP", 1, "case", "を"), (3, "表", "NOUN", 5, "obl", "表"),
                          (4, "に", "ADP", 3, "case", "に"), (5, "置く", "VERB", 7, "acl", "置い"), (6, "た", "AUX", 5, "aux", "た"),
                          (7, "己", "NOUN", 9, "nsubj", "己"), (8, "は", "ADP", 7, "case", "は"), (9, "去る", "VERB", 0, "ROOT", "去る"),
                          (10, "。", "PUNCT", 9, "punct", "。")]
    lines = ["表に置いた丙は白い", "丙を表に置いた己は去る", "甲「丙は表に」"]
    plain = _talk(lines)
    with P.watch() as marks:
        seen = _talk(lines)
    assert _dump(plain["波"]["記録"]) == _dump(seen["波"]["記録"]) and (plain["波"]["器"].a == seen["波"]["器"].a).all()
    a, b, c = P.at(marks, TR.PT_TRY)
    assert a["印"] == TR.FORM_NONE and a["仮候補"][0]["仮候補の位置"] == 5 and a["仮候補"][0]["現行の組の数"] == 0 and a["票にした"] == "しない"
    assert b["印"] == TR.FORM_HAVE and b["仮候補"][0]["句"] == "己" and b["仮候補"][0]["現行の組の数"] == 1     # 連体の先が人: 現行の組は既に在る
    assert c["印"] == TR.NO_FORM and c["仮候補"] == []
    assert [m["印"] for m in P.at(marks, TR.PT_READ)][0].startswith("場所は在るが物の名詞が付かない")
    assert [m["印"] for m in P.at(marks, TR.PT_KEEP)][0] == TR.IDLE                                     # 仮候補は保存されない


def _at(place_words, who="甲", item="丙"):
    """場所の語を「の」で順に繋いだ文の語の並び（外側 → 場所の名詞）。"""
    n = len(place_words)
    toks = [(1, who, "NOUN", 0, "dep", who), (2, item, "NOUN", 0, "nsubj", item), (3, "は", "ADP", 2, "case", "は")]
    pos = 4
    idx = []
    for w in place_words:
        idx.append(pos)
        pos += 2
    verb = pos
    for k, w in enumerate(place_words):
        last = k == n - 1
        toks.append((idx[k], w, "NOUN", verb if last else idx[k + 1], "obl" if last else "nmod", w))
        toks.append((idx[k] + 1, "に" if last else "の", "ADP", idx[k], "case", "に" if last else "の"))
    toks.append((verb, "ある", "VERB", 0, "ROOT", "ある"))
    return [(t[0], t[1], t[2], verb if t[3] == 0 and t[0] != verb else t[3], t[4], t[5]) for t in toks]


def test_v04_place_chain_tells_a_finer_wording_from_a_different_place():
    S = T.T.S
    S["甲「丙は庭の台の箱に」"], S["乙「丙は庭の台の箱の底に」"] = _at(["庭", "台", "箱"]), _at(["庭", "台", "箱", "底"], "乙")
    S["丁「丙は台の箱に」"], S["己「丙は庭の台の籠に」"] = _at(["台", "箱"], "丁"), _at(["庭", "台", "籠"], "己")
    lines = ["甲「丙は庭の台の箱に」", "乙「丙は庭の台の箱の底に」", "丁「丙は台の箱に」", "己「丙は庭の台の籠に」"]
    plain = _talk(lines)
    with P.watch() as marks:
        seen = _talk(lines)
    assert _dump(plain["波"]["記録"]) == _dump(seen["波"]["記録"])
    place = P.at(marks, TR.PT_READ)[1]["述語"][0]["採った場所"][0]
    assert place["連なり"] == ["庭", "台", "箱", "底"] and place["表示"] == "箱の底"              # 表示は 1 段、連なりは全部
    rel = {tuple(r["行"]): r for r in TR.place_pairs(marks)}
    assert rel[(1, 2)]["関係"] == TR.HEAD_IN and not rel[(1, 2)]["表示の印が同じ"]              # 後ろに語が足された（より細かい）
    assert rel[(1, 3)]["関係"] == TR.TAIL_IN and rel[(1, 3)]["表示の印が同じ"]                  # 前の語が省かれただけ。表示は同じ
    assert rel[(1, 4)]["関係"] == TR.APART and rel[(2, 4)]["関係"] == TR.APART                 # 別の入れ物
    assert TR.relate(["a"], ["a"]) == TR.SAME and len(rel) == 6


def test_v05_question_mark_leaves_out_the_speaker_and_names_the_shape_of_a_partial_match():
    with P.watch() as marks:
        t = _talk(["甲「丙は表に」"])
        F.ask(t, T.Q, T.parse)
    row = P.at(marks, TR.PT_ASK)[0]["保存した行"][0]
    assert row["候補"] == [TR.cid("丙", "表の台")] and row["照合"] == "一致" and row["部分一致の形"] == []     # 話者（甲）との組は並べない
    assert TR._part_shape("丙丁", "丙丁戊") == "問いの句が行の句の前の部分" and TR._part_shape("丁戊", "丙丁戊") == "問いの句が行の句の後ろの部分"
    assert TR._part_shape("丁", "丙丁戊") == "問いの句が行の句の途中" and TR._part_shape("丙丁戊", "丁") == "行の句が問いの句の一部"


def test_v06_loose_nouns_keep_their_position_and_the_word_before_a_phrase_is_recorded():
    S = T.T.S
    # 物の名詞（位置 1）が、述語でなく場所の名詞に掛かってしまった形。述語は文末の名詞に連体で掛かる。
    S["丙なら台の箱に置いた筈"] = [(1, "丙", "NOUN", 3, "acl", "丙"), (2, "なら", "AUX", 1, "aux", "なら"), (3, "台", "NOUN", 5, "nmod", "台"),
                           (4, "の", "ADP", 3, "case", "の"), (5, "箱", "NOUN", 7, "obl", "箱"), (6, "に", "ADP", 5, "case", "に"),
                           (7, "置く", "VERB", 9, "acl", "置い"), (8, "た", "AUX", 7, "aux", "た"), (9, "筈", "NOUN", 0, "ROOT", "筈")]
    lines = ["丙なら台の箱に置いた筈", "甲「丙は表に」"]
    plain = _talk(lines)
    with P.watch() as marks:
        seen = _talk(lines)
        F.ask(seen, T.Q, T.parse)
    assert _dump(plain["波"]["記録"]) == _dump(seen["波"]["記録"]) and (plain["波"]["器"].a == seen["波"]["器"].a).all()
    a, b = P.at(marks, TR.PT_LOOSE)
    assert a["印"] == TR.LOOSE_ALONE and b["印"] == TR.NO_LOOSE and a["票にした"] == "しない"
    by = {n["位置"]: n for n in a["名詞"]}
    assert sorted(by) == [1, 9]                                                           # 場所の連なりの名詞（位置 3）は並べない
    assert by[1]["場所の名詞の下に在る"] and by[1]["場所を持つ述語より前"] and not by[1]["述語が連体で掛かる先"]
    assert by[9]["述語が連体で掛かる先"] and not by[9]["場所を持つ述語より前"] and not by[9]["場所の名詞の下に在る"]
    pair = P.at(marks, TR.PT_READ)[1]["組"][0]
    assert pair["前の語"]["位置"] == 1 and pair["前の語"]["品詞"] == "NOUN"                      # 句のすぐ前の語（ここでは話者）
    ask = P.at(marks, TR.PT_ASK)[0]
    assert ask["問いの物"][0]["前の語"] is None and ask["票にしない候補"] == []
