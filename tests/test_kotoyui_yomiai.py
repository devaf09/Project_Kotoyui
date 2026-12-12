"""読み合い v0.1 の確かめ（偽の LLM と、数えるだけの核。解析は使わない）。整えの決まりと、区切りの流れ・日の進め方・集計。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import kotoyui_bot as B  # noqa: E402
import kotoyui_yomiai as Y  # noqa: E402


class _Last:
    """確かめ用の核: 最後に聞いた行の「に」の前を答える。2 行続けて違えば 1 回だけ聞き返し、そのあとは最後の行で答える。"""

    def __init__(self, parse=None):
        pass

    def new(self):
        return dict(聞いた行=0)

    def day(self, mind, steps):
        said, out, asked = [], [], False
        for st in steps:
            if "行" in st:
                said.append(st["行"].split("「")[1].rstrip("」"))
                continue
            place = [s.split("は")[1].split("に")[0] for s in said]
            split = len(place) >= 2 and place[-1] != place[-2] and not asked
            back = "どちら？" if split else None
            asked = asked or bool(back)
            kind = "保留" if split or not place else "回答"
            out.append(dict(返事=back or (place[-1] if kind == "回答" else "?"), 種類=kind, 回答=place[-1] if kind == "回答" else "保留",
                            聞き返し=back, 保留の理由="割れ" if split else None, 根拠=[], 記録=None))
        return dict(聞いた行=mind["聞いた行"] + len(said)), out


B.register("最後", _Last)


def test_cleaning_rules():
    assert Y.facts("1. 甲は表にいる。\n- 「乙」は裏にある\nこれは説明です\n丙は上にある\n丁は下にある") == ["甲は表にいる", "乙は裏にある", "丙は上にある"]
    assert Y.facts("なし") == [] and Y.answer("分からない") is None and Y.answer("甲は表にいる。") == "甲は表にいる"
    assert Y.question("はい。\n甲はどこ?") == "甲はどこ？" and Y.question("なし") is None


def test_flow_days_and_tally():
    replies = iter(["甲は表にいる。", "甲はどこ？", "甲は表にいる。", "甲は裏にいる。", "甲は表にいる。",      # 区切り 1: 2 体が割れ、聞き返し、確かめ役
                    "なし", "なし",                                                              # 区切り 2: 問い無し
                    "乙は上にある。", "乙はどこ？", "乙は上にある。", "分からない"])                   # 区切り 3（2 日目）: 割れない
    roles = []

    def chat(system, user):
        roles.append(system)
        return next(replies)
    res = Y.read_together([["あ", "い"], ["う"], ["え"]], chat, B.Bot(core="最後"), per_day=2)
    r1, r2, r3 = res["区切りごと"]
    assert (r1["日"], r2["日"], r3["日"]) == (1, 1, 2)
    assert r1["ことゆい_前"]["回答"] == "表" and r1["前の一致"] == dict(読み手=True, 聞き手=False)
    assert r1["ことゆい_後"]["聞き返し"] == "どちら？" and r1["確かめ役の答え"]["渡した行"] == "甲は表にいる" and r1["ことゆい_確かめの後"]["回答"] == "表"
    assert r2["聞き手の問い"]["問い"] is None and "ことゆい_前" not in r2
    assert r3["ことゆい_後"]["回答"] == "上" and "確かめ役の答え" not in r3 and r3["聞き手の答え"]["渡した行"] is None
    assert roles.count(Y.SYS_CHECK) == 1 and roles.count(Y.SYS_ANS) == 4
    t = res["集計"]
    assert (t["区切り"], t["問い"], t["渡した言い直しの行"], t["前に回答した問い"], t["聞き返した問い"]) == (3, 2, 2, 2, 1)
    assert t["前の回答が読み手の答えに含まれた"] == 2 and t["前の回答が聞き手の答えに含まれた"] == 0 and t["経験"] is None


def test_runner_loads_and_talks_to_a_chat_function(tmp_path, monkeypatch):
    """道具が読み込めて、本文のファイルから記録まで通る事（LLM の口は偽物に差し替える。311 節の後の直し: 道具に書き誤りが在り、読み込みで止まった）。"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import json
    import kotoyui_yomiai_run as R
    text, out = tmp_path / "t.txt", tmp_path / "o.json"
    text.write_text("あ\nい\n\nう\n", encoding="utf-8")
    monkeypatch.setattr(R, "ollama", lambda host, model, log: (lambda system, user: log.append(0.0) or "なし"))
    monkeypatch.setattr(sys, "argv", ["x", "--text", str(text), "--out", str(out), "--lines", "2", "--chunks", "2", "--core", "最後"])
    R.main()
    res = json.loads(out.read_text(encoding="utf-8"))
    assert res["設定"]["区切り"] == 2 and res["設定"]["LLMの呼び出し"] == 4 and res["集計"]["問い"] == 0


def test_restate_compare_keeps_conditions_apart_and_passes_only_the_restatement():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import kotoyui_restate_run as C
    seen = []

    def chat(system, user):
        seen.append((system, user))
        return "甲は上にいる。" if "一" in user else "説明だけ"
    spec = {"問い": "？", "条件": {"a": ["x「甲は下にいる」", "x「乙は一にいる」"], "b": ["x「甲は下にいる」"]}}
    res = C.compare(spec, chat, lambda: B.Bot(core="最後"))
    assert seen == [(Y.SYS_READ, "x「甲は下にいる」\nx「乙は一にいる」"), (Y.SYS_READ, "x「甲は下にいる」")]
    assert res["a"]["その後"]["回答"] == "上" and res["a"]["言い直し"]["渡した行"] == [Y.READER + "「甲は上にいる」"]
    assert res["b"]["言い直し"]["渡した行"] == [] and res["b"]["その後"]["種類"] == "保留" and res["b"]["単独"]["回答"] == "下"


def test_pick_tells_whether_a_passed_line_was_taken_as_a_place_report():
    import test_i49zzzzz_small_loop as T
    bot = B.Bot(parse=T.parse)
    assert Y.pick(bot, "甲「丙は表に」") == dict(拾えた=True, 落ちた段=None)
    assert Y.pick(B.Bot(core="最後"), "甲「丙は表に」") is None


def test_listener_can_be_given_only_the_restatement():
    seen = []

    def chat(system, user):
        seen.append((system, user))
        return {Y.SYS_READ: "甲は表にいる。", Y.SYS_ASK: "甲はどこ？"}.get(system, "甲は表にいる。")
    res = Y.read_together([["本文の行"]], chat, B.Bot(core="最後"), listener="言い直し")
    assert seen[1] == (Y.SYS_ASK, "甲は表にいる") and "本文の行" in seen[2][1] and seen[3][1].startswith("本文:\n甲は表にいる\n")
    assert res["聞き手が見る物"] == "言い直し" and res["集計"]["二体の答えが同じ文"] == 1 and res["集計"]["拾えたかを見た行"] == 0


def test_restate_compare_with_the_event_keeping_reader_passes_lines_without_choosing_by_form():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import kotoyui_restate_run as C
    seen = []

    def chat(system, user):
        seen.append(system)
        return "1. 甲は表に入った。\n2. 甲は裏に入る予定だ。"
    res = C.compare({"問い": "？", "条件": {"a": ["x「甲は下にいる」"]}}, chat, lambda: B.Bot(core="最後"), reader="出来事")
    assert seen == [Y.SYS_READ_EVENTS]
    assert res["a"]["言い直し"]["渡した行"] == [Y.READER + "「甲は表に入った」", Y.READER + "「甲は裏に入る予定だ」"]
    assert Y.events("なし") == [] and len(Y.events("\n".join("あ" * i for i in range(1, 9)))) == Y.MAX_EVENTS


def test_replay_copies_reader_and_question_and_calls_only_the_listener_answer():
    seen = []

    def chat(system, user):
        seen.append((system, user))
        return "分からない"
    old = [dict(読み手の言い直し=dict(生="甲は表にいる。"), 聞き手の問い=dict(生="甲はどこ？"), 読み手の答え=dict(生="甲は表にいる。"))]
    res = Y.read_together([["本文の行"]], chat, B.Bot(core="最後"), listener="言い直し", replay=old)
    r = res["区切りごと"][0]
    assert len(seen) == 1 and seen[0][1].startswith("本文:\n甲は表にいる\n") and r["写し"] and res["写し"]
    assert r["読み手の答え"]["生"] == "甲は表にいる。" and r["聞き手の答えの型"] == dict(型="分からない", 見た行に在る=False)


def test_replay_keeps_the_copied_question_when_the_listener_sees_nothing():
    seen = []

    def chat(system, user):
        seen.append((system, user))
        return "分からない"
    old = [dict(読み手の言い直し=dict(生="なし"), 聞き手の問い=dict(生="甲はどこ？"), 読み手の答え=dict(生="甲は表にいる。"))]
    bot = B.Bot(core="最後")
    res = Y.read_together([["本文の行"]], chat, bot, listener="言い直し", replay=old)
    r = res["区切りごと"][0]
    assert r["聞き手の問い"]["問い"] == "甲はどこ？" and len(seen) == 1 and seen[0][1] == "本文:\n\n\n問い: 甲はどこ？"
    assert r["聞き手の答えの型"]["型"] == "分からない" and "根拠" in r["ことゆい_後"]
    assert Y.answer("分からない") is None   # 答えでない返事は、ことゆいに渡さない（票に成らない）
