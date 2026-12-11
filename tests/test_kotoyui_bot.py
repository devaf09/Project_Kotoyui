"""小さな BOT の入口 v0.1 の確かめ（手で書いた語の並び、架空）。循環の道具と同じ結果に成る事、日をまたぐ事、保存して再開できる事。"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kotoyui_bot as B  # noqa: E402
import test_i49zzzzz_small_loop as T  # noqa: E402

L, parse = T.L, T.parse


def _feed(bot, steps):
    out = []
    for st in steps:
        if "行" in st:
            bot.say(st["行"])
        else:
            out.append(bot.ask(st["問い"]))
    return out


def test_bot_gives_the_same_rows_as_the_loop_over_two_days():
    want = L.run([T.DAY1, T.DAY2], parse)
    bot = B.Bot(parse=parse)
    d1 = _feed(bot, T.DAY1)
    assert [(e["出どころ"], e["結果"]) for e in bot.experience()["経験"]] == [("甲", "支持"), ("乙", "反証")]   # 今日の分も見える
    assert bot.next_day() == 2
    d2 = _feed(bot, T.DAY2)
    assert [r["記録"] for r in d1] == want["日ごと"][0] and [r["記録"] for r in d2] == want["日ごと"][1]
    assert d1[0]["種類"] == L.HOLD and d1[0]["返事"] == L.F.ASK_BACK        # 割れたら聞き返しの文を返す
    assert d1[1]["種類"] == L.ANSWER and d1[1]["返事"] == "表の台"          # 返事のあとは回答
    assert d2[0]["種類"] == L.LEAN and d2[0]["返事"] == B.MAYBE + "表の台"  # 翌日は経験からの仮の答え


def test_bot_without_experience_says_it_does_not_know_after_asking_back_once():
    bot = B.Bot(parse=parse)
    first, again = _feed(bot, T.DAY2 + [{"問い": T.Q2}])
    assert first["返事"] == L.F.ASK_BACK and again["種類"] == L.HOLD and again["返事"] == B.DUNNO


def test_bot_save_and_load_continue_the_same_way(tmp_path):
    bot = B.Bot(parse=parse)
    _feed(bot, T.DAY1)
    bot.next_day()
    bot.say(T.DAY2[0]["行"])
    p = str(tmp_path / "bot.json")
    bot.save(p)
    back = B.Bot.load(p, parse=parse)
    assert back.state() == bot.state()
    assert [r["記録"] for r in _feed(back, T.DAY2[1:])] == L.run([T.DAY1, T.DAY2], parse)["日ごと"][1]


def test_link_needs_mark_and_note():
    try:
        B.Bot(parse=parse, link=True)
    except AssertionError:
        return
    raise AssertionError("止まらなかった")
