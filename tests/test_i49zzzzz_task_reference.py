"""I49zzzzz: 状態の読み方を固定し、対象の受け渡しだけを変えて読む（作り物で確かめる）。"""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "intervention"), os.path.join(HERE, "..", "tools"), HERE]
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_task_reference as R  # noqa: E402
from test_i49zzzz_target_verb import TAILS, clause, two, world  # noqa: E402

S = {"完了": "完了", "進行中": "進行中", "中断": "中断"}


def surf(toks):
    return "".join(t[5] for t in toks)


def plain(words):
    """名詞と助詞だけの問い（述語が無い）。"""
    return [(i, w, "NOUN" if len(w) > 1 or w not in "とをはまず。、" else "ADP", 0, "dep", w) for i, w in enumerate(words, 1)]


def bare(verb, state):
    """対象の名前が無い答え: 述語と後ろの言い方だけ。"""
    toks = [(1, verb, "VERB", 0, "ROOT", verb)]
    for k, (lem, pos, dep) in enumerate(TAILS[state], 2):
        toks.append((k, lem, pos, 1, dep, lem))
    return toks


def hist(us):
    """us = [(印, 語)] → 履歴の文字列と発話。"""
    return "".join(f"{w}「{surf(t)}」" for w, t in us), [(w, surf(t), t) for w, t in us]


def evals():
    out, n = [], 0
    for topic, (x, y, vx, vy) in enumerate((("橋", "門", "直す", "閉める"), ("井戸", "樽", "掘る", "洗う"))):
        for ver, (sx, sy) in enumerate((("中断", "完了"), ("進行中", "中断"))):
            q = plain([x, "と", y, "は"])
            q1 = plain([x, "と", y, "を", "聞く", "。", "まず", x, "は"])
            q2 = plain([y, "は"])
            worlds = {"明記": [("問", q), ("答", two(x, vx, sx, y, vy, sy))],
                      "前者後者": [("問", q), ("答", two("前者", vx, sx, "後者", vy, sy))],
                      "対話明記": [("問", q1), ("答", clause(1, x, vx, sx, 0)), ("問", q2), ("答", clause(1, y, vy, sy, 0))],
                      "対話省略": [("問", q1), ("答", bare(vx, sx)), ("問", q2), ("答", bare(vy, sy))],
                      "対応不明": [("問", q), ("答", two("一つ", vx, sx, "もう一つ", vy, sy))]}
            for c, us in worlds.items():
                h, u = hist(us)
                for tgt, st in ((x, sx), (y, sy)):
                    n += 1
                    out.append(dict(ID=f"Q{n:04d}", 題材=f"題{topic}", 条件=c, 版=str(ver), 正解=R.UNDECIDABLE if c == "対応不明" else st, 履歴=h,
                                    照会対象=tgt, 対象たち=sorted({x, y}), 履歴の語=us[0][1], 発話=u))
    return out


def train():
    tr, _ = world()
    return [dict(状態=r["状態"], 言い方の語=r["言い方の語"]) for r in tr]


def test_utterances_split_and_reject():
    assert R.utterances("問「aとb」答「c」") == [("問", "aとb"), ("答", "c")]
    with pytest.raises(ValueError):
        R.utterances("問「a」 余り")


def test_hold_target_modes():
    assert R.hold_target("橋と門を聞く。まず橋は", ["橋", "門"], "新しい方") == "橋"
    assert R.hold_target("橋と門は", ["橋", "門"], "新しい方") == "門"
    assert R.hold_target("橋と門は", ["橋", "門"], "一つだけ") == R.UNDECIDABLE
    assert R.hold_target("門は", ["橋", "門"], "一つだけ") == "門"
    assert R.hold_target("何も", ["橋", "門"], "一つだけ") is None


def test_measure_separates_passing_from_reading():
    res = R.measure(train(), evals())
    C = res["条件ごと"]
    m = lambda c, k: C[c]["読み方ごと"][k]                                                      # noqa: E731
    assert m("明記", "答えの中だけ")["当たり"] == 8 and m("明記", "答えの中だけ")["両対象当たりの履歴"] == "4 / 4"
    assert m("前者後者", "答えの中だけ")["当たり"] == 0 and m("前者後者", "答えの中だけ")["保留"] == {T.NO_CLUE: 8}
    assert m("前者後者", "上限 人の対応を渡す")["当たり"] == 8
    assert m("前者後者", "答えの中だけ")["名前を書いた版で当たり省略で落ちた"] == 8
    assert m("対話明記", "答えの中だけ")["当たり"] == 8
    assert m("対話省略", "答えの中だけ")["当たり"] == 0
    assert m("対話省略", "直前の対象・新しい方")["当たり"] == 8 and C["対話省略"]["引き継ぎ先が合う"]["直前の対象・新しい方"] == "8 / 8"
    one = m("対話省略", "直前の対象・一つだけ")
    assert one["当たり"] == 4 and one["保留"] == {R.UNDECIDABLE: 4}                              # 最初の問いには 2 対象が出るので、最初の答えは保留
    assert C["対話省略"]["引き継ぎ先が合う"]["直前の対象・一つだけ"] == "4 / 8"
    assert m("対応不明", "直前の対象・一つだけ")["聞き返し・保留できた"] == 8
    assert m("対応不明", "上限 人の対応を渡す")["聞き返し・保留できた"] == 8
    assert m("対話省略", "今の方式")["当たり"] == 0                                              # 問いには述語が無いので、丸ごとの B は手掛かり無し
    assert all(w not in json.dumps(res, ensure_ascii=False) for w in ("橋", "井戸", "直す", "掘る"))


def test_swapped_state_is_called_mixup():
    ev = evals()
    rows = [r for r in ev if r["条件"] == "明記"][:2]
    x = dict(rows[0])
    x["発話"] = [x["発話"][0], ("答", *[(surf(t), t) for t in [two(rows[1]["照会対象"], "直す", "中断", rows[0]["照会対象"], "閉める", "完了")]][0])]
    res = R.measure(train(), [x, rows[1]])
    assert res["行ごと"][0]["外れの分け"]["答えの中だけ"] == "取り違えの疑い"


def test_runner_loads(tmp_path):
    import i49zzzzz_task_reference_run as RUN
    inp = [dict(ID="A0001", 履歴="問「橋と門は」答「直した」", 照会対象="橋"), dict(ID="A0002", 履歴="問「橋と門は」答「直した」", 照会対象="門")]
    gold = [dict(ID="A0001", 題材="t", 条件="明記", 版="0", 正解状態="完了"), dict(ID="A0002", 題材="t", 条件="明記", 版="0", 正解状態="中断")]
    rows = RUN.load_inputs(inp, gold)
    assert rows[0]["対象たち"] == ["橋", "門"] and rows[0]["発話"][1][:2] == ("答", "直した")
    with pytest.raises(AssertionError):
        RUN.load_inputs(inp[:1], gold)
