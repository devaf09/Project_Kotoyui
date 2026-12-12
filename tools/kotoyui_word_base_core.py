"""語の性質の経験 v0.1（研究担当 #868・#871、責任者 12/12 23:01「決まりを足さず、経験や聞き返しで語の性質を学ぶ」。道具の中だけ、通常入口は変えない）。

BOT の核（docs/bot_guide.md の形）。中身は既定の核「循環」（小さな認知循環 v0.1）をそのまま通し、その上に 1 つだけ足す:
  学ぶ: 台本の聞き返し（{"聞き返し": 文}。台本による介入で、ことゆいの判断に数えない）が「何の◯◯？」の形
        （「何」が「の」で係る語 ◯◯）で、その次の行に ◯◯ が「の」で係る語（基準）付きで出たら、◯◯ を「基準を要る語」として
        出典（日・今日の行の番号・基準の語）付きで持ち越しに記す。次の行に ◯◯ が基準付きで出なければ記さない（記録だけ残す）。
  使う: 問いのたびに、循環の返事の根拠の行（回答なら根拠の行、回答でなければ今日の全部の行）に、基準を要る語が「の」で係る語なしで
        出ていたら、返事を「何の◯◯？」にして、種類を保留にする（循環の回答そのものは「回答」の欄にそのまま残す）。
語の一覧・例外の表は持たない（何を基準を要る語にするかは、聞き返しと返事の経験だけで決まる）。
手で置いた値: 聞き返しの型「何の◯◯？」、基準 = 「の」で係る語（係り nmod）、使う時に見る行（根拠の行、無ければ今日の全部の行）。しきい値・係数は無い。
使い方: python tools/kotoyui_bot_cli.py --plugin tools/kotoyui_word_base_core.py --core 語の性質 …（台本の聞き返しは道具 kotoyui_word_base_run.py から入れる）。
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402

VERSION = "語の性質の経験 v0.1"
NAME = "語の性質"
ASK = "聞き返し"
WHAT = "何"
BASE_DEP = "nmod"


def _children(toks, i):
    return [t for t in toks if t[3] == i]


def asked_word(toks):
    """「何の◯◯？」の ◯◯（「何」が nmod で係る語）。無ければ None。"""
    for t in toks:
        if t[1] == WHAT and t[4] == BASE_DEP and t[3]:
            return toks[t[3] - 1][1]
    return None


def based(toks, word):
    """行の中の word の出方。→ [基準の語 か None, ...]（出た回数だけ）。"""
    return [next((c[1] for c in _children(toks, t[0]) if c[4] == BASE_DEP), None) for t in toks if t[1] == word]


class WordBaseCore:
    def __init__(self, parse=None, **flags):
        self.loop = B.LoopCore(parse=parse, **flags)
        self.parse = self.loop.parse

    def new(self):
        return dict(版=VERSION, 循環=self.loop.new(), 基準を要る語={})

    def day(self, mind, steps):
        today = mind["循環"]["日"] + 1
        loop_mind, replies = self.loop.day(mind["循環"], [s for s in steps if ASK not in s])
        words = {w: list(v) for w, v in mind["基準を要る語"].items()}
        lines, pending, learn_log, out, qi = [], None, [], [], 0
        for st in steps:
            if ASK in st:
                pending = dict(聞き返し=st[ASK], 語=asked_word(self.parse(st[ASK])), 行の番号=len(lines) + 1)
            elif "行" in st:
                lines.append(st["行"])
                if pending:
                    bs = [b for b in based(self.parse(st["行"]), pending["語"]) if b] if pending["語"] else []
                    if bs:
                        words.setdefault(pending["語"], []).append(dict(日=today, 行=len(lines), 基準=bs[0]))
                    learn_log.append(dict(pending, 返事の行=len(lines), 記した=bool(bs), 基準=bs[0] if bs else None))
                    pending = None
            else:
                r = dict(replies[qi])
                qi += 1
                look = [g["行"] for g in r["根拠"] or []] if r["種類"] == "回答" else list(range(1, len(lines) + 1))
                hit = next(((n, w) for n in look if 1 <= n <= len(lines) for w in words
                            if None in based(self.parse(lines[n - 1]), w)), None)
                use = None
                if hit:
                    n, w = hit
                    use = dict(語=w, 行=n, 経験の出典=words[w], 循環の返事=r["返事"], 循環の種類=r["種類"])
                    r.update(返事=f"{WHAT}の{w}？", 種類="保留", 聞き返し=f"{WHAT}の{w}？", 保留の理由="基準を要る語に基準が無い（経験）")
                r.update(語の性質の使用=use, 見た行=look, 基準を要る語=sorted(words))
                out.append(r)
        if pending:
            learn_log.append(dict(pending, 返事の行=None, 記した=False, 基準=None))
        new = dict(mind, 循環=loop_mind, 基準を要る語=words, 学びの記録=mind.get("学びの記録", []) + [dict(日=today, 記録=learn_log)] if learn_log else mind.get("学びの記録", []))
        return new, out

    def experience(self, mind):
        return dict(mind["循環"]["経験"], 基準を要る語=mind["基準を要る語"])   # 循環の経験と同じ形に 1 欄足す（/状態・読み合いの集計がそのまま読める）


def scripted_ask(bot, text):
    """台本による聞き返しを今日の台本に入れる（ことゆいの判断ではない）。"""
    bot.today.append({ASK: text})


B.register(NAME, WordBaseCore)
