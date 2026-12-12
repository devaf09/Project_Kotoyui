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


class _Echo:
    """確かめ用の別の核: 聞いた行の数を持ち越し、問いには行の数を答える。"""

    def __init__(self, parse=None, shout=False):
        self.shout = shout

    def new(self):
        return dict(行の数=0)

    def day(self, mind, steps):
        n, out = mind["行の数"], []
        for st in steps:
            if "行" in st:
                n += 1
            else:
                out.append(dict(返事=str(n) + ("！" if self.shout else ""), 種類="回答", 回答=str(n), 聞き返し=None, 保留の理由=None, 根拠=[], 記録=None))
        return dict(行の数=n), out


def test_another_core_can_be_plugged_in_under_the_same_mouth(tmp_path):
    B.register("数える", _Echo)
    bot = B.Bot(core="数える", shout=True)
    bot.say("あ")
    bot.say("い")
    assert bot.ask("？")["返事"] == "2！" and bot.next_day() == 2
    bot.say("う")
    p = str(tmp_path / "echo.json")
    bot.save(p)
    back = B.Bot.load(p)
    assert back.ask("？")["返事"] == "3！" and back.experience() is None and back.state()["核"] == "数える"


def test_split_lists_candidates_with_shares():
    """v0.3: 割れた問いの返事に、場所の候補ごとの支持と割合（支持 ÷ 合計、多い順、10 個まで）が付く。判断は変えない。"""
    bot = B.Bot(parse=parse)
    d1 = _feed(bot, T.DAY1)
    c = d1[0]["候補"]
    assert d1[0]["種類"] == L.HOLD and len(c) == 2
    assert abs(sum(x["割合"] for x in c) - 1) < 1e-3 and c[0]["支持"] >= c[1]["支持"]
    rows = B.shares([dict(場所=str(i), 支持=float(i)) for i in range(15)])
    assert len(rows) == 10 and rows[0]["場所"] == "14" and all(r["支持"] > 0 for r in rows)
    assert B.shares(None) == [] and B.shares([dict(場所="x", 支持=0.0)]) == []
