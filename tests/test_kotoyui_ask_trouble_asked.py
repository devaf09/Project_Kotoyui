"""聞いた履歴の有無の診断の道具の形のテスト（空の解析と、手で組んだ読みだけ）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kotoyui_ask_trouble_asked_run as H  # noqa: E402

FAKE = {
    H.REC18: dict(物=None, 先="鞄", 日=18, 実行=True, 否定=[], 主な述語="入れる"),
    H.REC20: dict(物=None, 先="鞄", 日=20, 実行=True, 否定=[], 主な述語="入れる"),
    "覚えていない": dict(実行=False, 否定=["ない"], 主な述語="覚える"),
    "消しゴムを入れたよ": dict(物="消しゴム", 実行=True, 否定=[], 主な述語="入れる"),
    "消しゴムは入れていないよ": dict(物="消しゴム", 実行=False, 否定=["ない"], 主な述語="入れる"),
}


def test_scenes_fixed():
    assert len(H.SCENES) == 7 and set(H.WANT_LAST) == set(H.SCENES) and H.STOP == ("知らない", "否定")
    assert all(s["手順"][0][0] == "問い" and s["手順"][-1][0] == "問い" for s in H.SCENES.values())


def test_outcome_four_kinds():
    assert H.outcome(FAKE["消しゴムを入れたよ"], "物") == "埋まった"
    assert H.outcome(FAKE["消しゴムは入れていないよ"], "物") == "否定"
    assert H.outcome(FAKE["覚えていない"], "物") == "知らない"
    assert H.outcome({}, "物") == "読めなかった"


def test_history_stops_asking_but_not_receiving(monkeypatch):
    monkeypatch.setattr(H.T.N, "read_rec", lambda toks, r3: dict(toks) if isinstance(toks, dict) else {})
    parse = lambda s, sents=False: FAKE.get(s, [])  # noqa: E731
    shape = H.K.look(parse, dict(名="x", 場面の文=[H.REC18], 問いの文=H.Q18, 値=H.V18, 期待="不明"), H.K.build([FAKE[H.REC18]]), {})["形"]
    memory = {"残した経験": dict(形=shape, how=H.A.ASKING)}
    off = H.play(parse, "③", H.SCENES["③ 覚えていないの後に新しい返事"], memory, False)
    on = H.play(parse, "③", H.SCENES["③ 覚えていないの後に新しい返事"], memory, True)
    assert off["問いごと"][1]["こちらから聞く行"] == [[1, "物"]] and off["返答済みの点を又聞いた"]
    assert on["問いごと"][1]["こちらから聞く行"] == [] and on["問いごと"][1]["受けられる行"] == [[1, "物"]] and not on["返答済みの点を又聞いた"]
    assert [h["促した者"] for h in off["履歴"]] == ["道具の取り出し", "道具の取り出し"]
    assert [h["促した者"] for h in on["履歴"]] == ["道具の取り出し", "促し無し（相手から）"]
    assert on["返事ごと"][1]["宛先"] == [1, "物"] and on["返事ごと"][1]["結果"] == "埋まった" and on["最後の問いで聞く行"] == []
    four = H.play(parse, "④", H.SCENES["④ 別の出来事で同じ点が欠ける"], memory, True)
    assert four["問いごと"][1]["受けられる行"] == [[2, "物"]] and four["問いごと"][2]["こちらから聞く行"] == []


def test_modes_redraw_and_move_by_experience(monkeypatch):
    monkeypatch.setattr(H.T.N, "read_rec", lambda toks, r3: dict(toks) if isinstance(toks, dict) else {})
    parse = lambda s, sents=False: FAKE.get(s, [])  # noqa: E731
    shape = H.K.look(parse, dict(名="x", 場面の文=[H.REC18], 問いの文=H.Q18, 値=H.V18, 期待="不明"), H.K.build([FAKE[H.REC18]]), {})["形"]
    memory = {"残した経験": dict(形=shape, how=H.A.ASKING), "別": dict(形={"分離": ["x"], "結合": ["x"]}, how="違いを確かめる")}
    again = H.play(parse, "①", H.SCENES["① 覚えていないの直後"], memory, H.MODES["履歴あり・引き直す"])
    assert again["問いごと"][1]["選んだ解き方"] == H.A.ASKING and again["問いごと"][1]["行き先"] == "違いを確かめる"
    mem2 = dict(memory, **{H.STOP_NAME: dict(形={"分離": shape["分離"] + [H.ASKED]}, how=H.GIVE_UP)})
    moved = H.play(parse, "①", H.SCENES["① 覚えていないの直後"], mem2, H.MODES["形に足す＋経験"])
    assert moved["問いごと"][0]["行き先"] == H.A.ASKING and moved["問いごと"][1]["行き先"] == H.GIVE_UP and H.ASKED in moved["問いごと"][1]["形"]
    assert moved["問いごと"][1]["形が止める経験と同じ"] and moved["問いごと"][1]["こちらから聞く行"] == []
    only = H.play(parse, "①", H.SCENES["① 覚えていないの直後"], memory, H.MODES["形に足すだけ"])
    assert H.ASKED in only["問いごと"][1]["形"] and only["問いごと"][1]["行き先"] == H.A.ASKING and only["問いごと"][1]["こちらから聞く行"] == [[1, "物"]]
    rule = H.play(parse, "①", H.SCENES["① 覚えていないの直後"], memory, H.MODES["基準・当てはめた決まり"])
    assert rule["問いごと"][1]["行き先"] == H.GIVE_UP and rule["問いごと"][1]["決まりで当てた"] and not rule["問いごと"][0]["決まりで当てた"]
    assert len(H.MODES) == 6 and list(H.EXTRA_SCENES) == [H.CONTRAST]
    four = H.play(parse, "④", H.SCENES["④ 別の出来事で同じ点が欠ける"], mem2, H.MODES["形に足す＋経験"])
    assert H.ASKED not in four["問いごと"][1]["形"] and H.ASKED in four["問いごと"][2]["形"]


def test_run_with_empty_parse_keeps_shape():
    out = H.run(lambda s, sents=False: [])
    assert "止まった" in out and H.lines_of(out)
