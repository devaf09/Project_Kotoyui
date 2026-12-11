"""ことゆいの小さな BOT の入口 v0.1（責任者 12/12「簡単な BOT 用インターフェースを作って試験してみたい」）。

新しい機構は足さない。小さな認知循環 v0.1（i49zzzzz_small_loop）を、1 行ずつ話しかけられる形に包むだけ:
  bot = Bot()                     # 解析（GiNZA）は最初の 1 回だけ読み込む。確かめでは parse= に代わりの関数を渡す
  bot.say("甲「丙は表に」")       # 1 行渡す（文の形は循環の台本の「行」と同じ。話者「…」の形なら出どころが付く）
  r = bot.ask("丙はどこ？")       # 問う。→ {返事, 種類, 回答, 聞き返し, 保留の理由, 根拠, 記録}
  bot.next_day()                  # 日を進める。会話の状態は捨て、経験だけ持ち越す（循環の決まりのまま）
  bot.save(path) / Bot.load(path) # 状態（持ち越し + 今日の台本 + 切り替え）を JSON で保存・再開
やり方: 今日ここまでの台本を持っておき、問いのたびに、日の始めの持ち越しから今日の台本を通し直す（同じ入力なら同じ結果。循環の部品は変えない）。
答えの種類は循環の判断の欄のまま（回答 / 仮の答え / 保留）。返事は、回答ならその中身、仮の答えなら「たぶん …」、聞き返しが出たらその文、それ以外の保留は「分かりません」。
切り替え（どれも既定は切、開発用）: mark = 修飾を残す、note = 出来事の控え、link = 経路を読み出しに使う（mark と note が要る）。
今できない事（入口と循環の今の限界のまま）: 場所（どこ）以外の中身の問い、判断の仕方の経験の持ち越し、聞き返しで対象を問う事。
手で置いた値: 返事の言い回し（「たぶん」「分かりません」）。しきい値は無い。
"""
from __future__ import annotations

import json

import i49zzzzz_small_loop as L

VERSION = "小さな BOT の入口 v0.1"
MAYBE, DUNNO = "たぶん ", "分かりません"


def _real_parse():
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    from i49zzzzz_shiori_run import make_parse
    return make_parse()


class Bot:
    def __init__(self, parse=None, mark=False, note=False, link=False, mind=None, today=None):
        assert not link or (mark and note), "link には mark と note が要る"
        self.parse = parse or _real_parse()
        self.flags = dict(mark=mark, note=note, link=link)
        self.mind = mind or L.new()        # 日の始めの持ち越し
        self.today = list(today or [])     # 今日ここまでの台本

    def _run(self):
        return L.day(self.mind, self.today, self.parse, **{k: True for k, v in self.flags.items() if v})

    def say(self, text):
        """1 行渡す。"""
        assert isinstance(text, str) and text.strip(), "空の行"
        self.today.append({"行": text})
        return len([s for s in self.today if "行" in s])

    def ask(self, question):
        """問う。→ 返事と記録。"""
        self.today.append({"問い": question})
        row = self._run()[1][-1]
        j, back = row["判断"], row["聞き返し"]
        reply = (j["中身"] if j["種類"] == L.ANSWER else MAYBE + j["中身"] if j["種類"] == L.LEAN
                 else back["文"] if back else DUNNO)
        return dict(返事=reply, 種類=j["種類"], 回答=row["入口の回答"], 聞き返し=back["文"] if back else None,
                    保留の理由=row["保留の理由"], 根拠=row["根拠"], 記録=row)

    def next_day(self):
        """日を進める。→ 新しい日の番号。"""
        self.mind, self.today = self._run()[0], []
        return self.mind["日"] + 1

    def experience(self):
        """今の時点の経験（今日の分を含む）。"""
        return (self._run()[0] if self.today else self.mind)["経験"]

    def state(self):
        return dict(版=VERSION, 切り替え=self.flags, 持ち越し=self.mind, 今日=self.today)

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.state(), f, ensure_ascii=False, indent=1)

    @classmethod
    def load(cls, path, parse=None):
        with open(path, encoding="utf-8") as f:
            st = json.load(f)
        return cls(parse=parse, mind=st["持ち越し"], today=st["今日"], **st["切り替え"])
