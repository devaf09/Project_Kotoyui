"""覗き口 v0.1 の確かめ（手で書いた語の並び、架空）。印は見るだけで、出力を変えない事。"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i49zzzzz_probe as P  # noqa: E402
import i49zzzzz_small_loop as L  # noqa: E402
import test_i49zzzzz_small_loop as T  # noqa: E402

F, J, E = L.F, L.F.J, L.E


def _dump(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, default=str)


def test_marks_do_nothing_when_nobody_watches_and_never_change_the_output():
    P.mark("どこか", "何か", 値=1)                                    # 集めていなければ素通り
    plain = L.run([T.DAY1, T.DAY2], T.parse)
    with P.watch() as marks:
        seen = L.run([T.DAY1, T.DAY2], T.parse)
    assert _dump(plain) == _dump(seen) and marks                      # 覗き口を開けても出力は同じ
    with P.watch() as again:
        pass
    assert again == [] and P._sink is None                            # 出たら閉じる


def test_one_cycle_leaves_a_trail_that_names_each_turn():
    with P.watch() as marks:
        L.run([T.DAY1, T.DAY2], T.parse)
    n = P.tally(marks)
    assert n[L.PT_DAY] == {"始まり": 2}
    assert n[F.PT_HEAR] == {"普通の行": 6, "聞き返しの後: 返事として受けた": 1}
    assert n[F.PT_ROAD] == {"波の道: 場所の問い": 3}
    assert n[F.PT_OUT] == {"保留: " + F.SPLIT_WHY: 2, "回答: " + F.FROM_THINK: 1}
    assert n[F.PT_BACK] == {"聞いた": 2, "聞かない: 回答が出ている": 1}
    assert n[E.PT_NOTE] == {"控えた": 2, "控えない: 割れた保留でない": 1}
    assert n[E.PT_SETTLE] == {"決着した": 1, "決着なし: 思考の波の回答でない": 2}
    assert n[E.PT_LEAN] == {"候補あり": 1, "候補なし: 経験なし": 1}
    assert n[L.PT_JUDGE] == {L.ANSWER: 1, L.LEAN: 1, L.HOLD + ": 経験から候補が出ない": 1}
    assert [m["印"] for m in P.at(marks, L.PT_JUDGE)] == [L.HOLD + ": 経験から候補が出ない", L.ANSWER, L.LEAN]   # 置いた順


def test_the_reply_gate_says_which_condition_turned_the_question_away():
    yn = dict(状態="未確定", 割れ=False, 出典=[], 提案=[], 問いの述語=[])
    cases = [(dict(wh=True), "疑問の語の有る問い"), (dict(yn=dict(yn, 状態="肯定")), "肯否の照合が未確定でない"),
             (dict(yn=dict(yn, 割れ=True)), "肯否の照合が割れている"), (dict(), "提案の行が無い"),
             (dict(yn=dict(yn, 提案=[dict(ID="1", 原形="x")]), lines=[]), "受けた行が無い"),
             (dict(yn=dict(yn, 提案=[dict(ID="1", 原形="x")]), lines=["甲「x」"]), "提案が最後の行より前に無い")]
    for kw, label in cases:
        with P.watch() as marks:
            assert J.reply(kw.get("lines", ["甲「x」", "乙「y」"]), kw.get("yn", yn), 1, kw.get("wh", False), T.parse) is None
        assert [m["印"] for m in marks] == ["条件の外: " + label]
    with P.watch() as marks:
        r = J.reply(["甲「x」", "乙「y」"], dict(yn, 提案=[dict(ID="1", 原形="x")]), 1, False, T.parse)
    assert r["状態"] == "保留" and [m["印"] for m in marks] == ["保留: 返事の話者が問いの主語でない"]


def test_tally_holds_only_point_and_label_names():
    with P.watch() as marks:
        L.run([T.DAY1, T.DAY2], T.parse)
    text = _dump(P.tally(marks))
    assert not any(w in text for w in ("甲", "乙", "丙", "丁", "戊", "表", "裏"))   # 数だけなら題材の語は出ない


def test_the_yesno_match_says_how_far_each_question_got():
    import test_i49zzzzz_shiori_yesno as YT
    Y = YT.Y

    def label(lines, q):
        plain = Y.decide(lines, q, YT.parse)
        with P.watch() as marks:
            assert _dump(Y.decide(lines, q, YT.parse)) == _dump(plain)          # 開けても出力は同じ
        return [m["印"] for m in P.at(marks, Y.PT_MATCH)], [m["印"] for m in P.at(marks, Y.PT_ASKED)]

    one = lambda s: [dict(ID="L1", 文=s)]                             # noqa: E731
    assert label(one("置いた"), "問丙") == (["結べた: 肯定"], ["疑問の述語が本文に無い"])
    assert label(one("提案"), "問丙だけ") == (["提案だけ"], ["疑問の述語が本文に有る"])
    assert label(one("乙置かず"), "問丙") == (["別の行為者だけ"], ["疑問の述語が本文に無い"])
    assert label(one("置いた"), "問丁だけ") == (["同じ原形の述語は有るが名詞が合わない"], ["疑問の述語が本文に無い"])
    assert label([], "問丙") == (["同じ原形の述語が本文に無い"], ["疑問の述語が本文に無い"])


def test_the_noun_gap_is_counted_only_when_the_nouns_do_not_line_up():
    import test_i49zzzzz_shiori_yesno as YT
    Y = YT.Y
    with P.watch() as marks:
        Y.decide([dict(ID="L1", 文="置いた")], "問丁だけ", YT.parse)
        Y.decide([dict(ID="L1", 文="置いた")], "問丙", YT.parse)        # 結べた時は置かない
    got = P.at(marks, Y.PT_GAP)
    assert [(m["印"], m["欠け"], m["問いの名詞"], m["本文に在る欠け"]) for m in got] == [
        ("欠け 1（問いの名詞はそれだけ） / 欠けた名詞は本文の述語に付いていない", 1, 1, 0)]


def test_the_vote_mark_carries_numbers_only_and_names_the_state_of_the_wave():
    with P.watch() as marks:
        L.run([T.DAY1, T.DAY2], T.parse)
    got = P.at(marks, F.PT_VOTE)
    assert [m["印"] for m in got] == [F.SW.T.SPLIT, F.SW.T.HAVE, F.SW.T.SPLIT]
    assert [m["候補の数"] for m in got] == [2, 2, 2] and all(m["幅"] == F.SW.T.MARGIN for m in got)
    assert [round(x) for x in got[1]["支持"]] == [2, 1] and abs(got[0]["支持の差"]) < F.SW.T.MARGIN <= got[1]["支持の差"]
    assert not any(w in _dump(got) for w in ("甲", "乙", "丙", "丁", "戊", "表", "裏"))
