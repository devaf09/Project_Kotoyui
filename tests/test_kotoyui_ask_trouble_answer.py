"""選んだ解き方を返す値に繋ぐ診断の道具の形のテスト（空の解析と、手で組んだ読みだけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_answer_run as W  # noqa: E402

H = W.H
FAKE = {
    H.REC18: dict(物=None, 先="鞄", 日=18, 実行=True, 否定=[], 主な述語="入れる"),
    W.NEG20: dict(物="消しゴム", 先="鞄", 日=20, 実行=False, 否定=["ない"], 主な述語="入れる"),
    W.NEG_BARE: dict(物="消しゴム", 実行=False, 否定=["ない"], 主な述語="入れる"),
    W.TWO[0]: dict(物="鉛筆", 先="鞄", 日=20, 実行=False, 否定=["ない"], 主な述語="入れる"),
    W.TWO[1]: dict(物="消しゴム", 実行=False, 否定=["ない"], 主な述語="入れる"),
}


def _parse(monkeypatch):
    monkeypatch.setattr(H.T.N, "read_rec", lambda toks, r3: dict(toks) if isinstance(toks, dict) else {})
    return lambda s, sents=False: FAKE.get(s, [])


def test_fixed():
    s = W.all_scenes()
    assert len(W.SCENES) == 5 and len(s) == 8 and len(W.COLS) == 4 and W.WANT_RETURN == {W.MAIN_SCENE: True}


def test_condition_same_row_vs_both(monkeypatch):
    parse = _parse(monkeypatch)
    s = W.all_scenes()
    q, _ = W.view(parse, s[W.MAIN_SCENE], {}, True)
    c = W.condition(q)
    assert c["判断"] == "c" and c["c_の行"] == [2] and c["B_の行"] == [2] and c["併存"] and c["同じ行"] == [2] and c["写しと印が合う"]
    assert W.values(q, c["同じ行"]) == [dict(物="消しゴム", 先="鞄", 日=20, 否定=["ない"], 根拠="S-2")]
    q, _ = W.view(parse, s["追加 別の品の否定と、日も先も無い否定の 2 行・20日の問い"], {}, True)
    c = W.condition(q)
    assert c["c_の行"] == [1] and c["B_の行"] == [2] and c["併存"] and c["同じ行"] == [] and c["写しと印が合う"]
    q, _ = W.view(parse, s["対照 日を述べない否定（補わない）・20日の問い"], {}, True)
    c = W.condition(q)
    assert c["c_の行"] == [] and c["B_の行"] == [2] and not c["併存"] and c["同じ行"] == []
    q, _ = W.view(parse, s["対照 別の日を述べた否定・18日の問い"], {}, True)
    assert W.condition(q)["B_の行"] == [] and W.condition(q)["判断"] == "a"


def test_run_with_empty_parse_keeps_shape():
    out = W.run(lambda s, sents=False: [])
    assert "止まった" in out and W.lines_of(out)


def test_given_experience_is_chosen_on_main_and_condition_stops_bare(monkeypatch):
    parse = _parse(monkeypatch)
    s = W.all_scenes()
    seed, _ = W.view(parse, s[W.MAIN_SCENE], {}, True)
    mem = {W.GIVEN: dict(形={W.A.MAIN[0]: list(seed["形"])}, how=W.RETURN)}
    q, _ = W.view(parse, s[W.MAIN_SCENE], mem, True)
    assert q["選んだ解き方"] == W.RETURN and W.values(q, W.condition(q)["同じ行"])
    q, _ = W.view(parse, s["対照 日を述べない否定（補わない）・20日の問い"], mem, True)
    assert q["選んだ解き方"] == W.RETURN and W.condition(q)["同じ行"] == []
    assert H.pick(q["形"], mem, skip=(W.RETURN,)) is None
