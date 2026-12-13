"""開いた問い v0.1（研究担当 #919、責任者の「開いた問い」の案に対応。道具の中だけ、通常入口は変えない）。

BOT の核。中身は核「語の性質」（語の性質の経験 v0.1）をそのまま通し、その上に「今日の開いた問い」を足す。
今日の台本を頭から通し直すたびに作り直す（持ち越しには入れない。翌日には残らない）。
  置く: 行を受けた時、問いの時と同じ読み（覚えている「基準を要る語」が「の」で係る語なしで出た）で不足が読めたら、
        開いた問い = {対象（その行の主語）、行、語、候補（1 つ前の行から、357 節の並べ方）、尋ねた（まだ）、解消（まだ）} を置く。
  当てる: 開いた問いが未解決の間に、同じ語が基準つきで出た行が来たら、その基準で解消する。尋ねた後でも、尋ねる前でもよい。
        ただし、その行に別の主語が書かれていれば、その行自身の報告と読み、当てない（主語が無いか、対象と同じ時だけ当てる）。
  機会: 台本の {"機会": true}（外から与えられた発話の機会。本文ではない）で、未解決でまだ尋ねていない開いた問いが在れば、
        聞き返しを 1 つ出して「尋ねた」にする（文は 358 節の形）。尋ね済みで未解決なら、繰り返さずに待つ。無ければ黙る。
  問い: 所在を問われて同じ不足に当たった時、解消済みなら「（基準）の◯◯」と答える（回答）。
        未解決でまだ尋ねていなければ、聞き返して「尋ねた」にする。尋ね済みで未解決なら、繰り返さずに「分かりません」（保留）。
基準が来なかった理由（分からないと言われた・関係ない一言だった）は読まない。どちらも「尋ねた後、まだ基準が来ていない」とだけ持つ。
手で置いた値: 当てない条件（別の主語が在る行）、機会で出す聞き返しは 1 つ、尋ねるのは 1 度、候補は 1 つ前の行から一段まで、
  返事の言い回し（358 節の 4 つと「分かりません」）。しきい値・語の表は無い。
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import kotoyui_bot as B  # noqa: E402
import kotoyui_base_candidate_run as C  # noqa: E402
import kotoyui_prev_base_core as PB  # noqa: E402
import kotoyui_word_base_core as W  # noqa: E402

VERSION = "開いた問い v0.1"
NAME = "語の性質＋開いた問い"
CHANCE = "機会"
SPEAK, WAIT, QUIET = "発話", "待つ", "黙る"
SUBJ = "nsubj"


def subjects(toks):
    return [t[1] for t in toks if t[4] == SUBJ]


class OpenCore(W.WordBaseCore):
    def _walk(self, mind, steps, replies):
        """今日の台本を頭から通し、開いた問いの移り変わりと、機会・問いごとの出力を作る。"""
        words = sorted(mind.get("基準を要る語", {}))
        lines, opens, out, qi = [], [], [], 0

        def unresolved(word=None):
            return [o for o in opens if o["解消"] is None and (word is None or o["語"] == word)]

        def ask_text(o):
            names = []
            for c in o["候補"]:
                if c["句"] not in names:
                    names.append(c["句"])
            return PB.question(names, o["語"])

        for st in steps:
            if "行" in st:
                lines.append(st["行"])
                n, toks = len(lines), self.parse(st["行"])
                subs = subjects(toks)
                for w in words:
                    bases = W.based(toks, w)
                    given = [b for b in bases if b]
                    if given:
                        for o in reversed(unresolved(w)):
                            if not subs or o["対象"] in subs:
                                o["解消"] = dict(基準=given[0], 行=n, 尋ねた後=o["尋ねた"] is not None)
                                break
                    if None in bases:
                        d, s = C.line_candidates(n - 1, lines[n - 2], self.parse) if n >= 2 else ([], [])
                        opens.append(dict(対象=subs[0] if subs else None, 行=n, 語=w, 候補=d + s, 尋ねた=None, 解消=None))
            elif CHANCE in st:
                todo = [o for o in unresolved() if o["尋ねた"] is None]
                if todo:
                    o = todo[0]
                    o["尋ねた"] = dict(時="機会", 行の後=len(lines))
                    out.append(dict(機会=True, 動き=SPEAK, 返事=ask_text(o), 対象=o["対象"], 開いた問い=_copy(opens)))
                else:
                    out.append(dict(機会=True, 動き=WAIT if unresolved() else QUIET, 返事=None, 開いた問い=_copy(opens)))
            elif W.ASK not in st:
                r = dict(replies[qi])
                qi += 1
                use = r.get("語の性質の使用")
                o = next((x for x in opens if use and x["行"] == use["行"] and x["語"] == use["語"]), None)
                if o and o["解消"]:
                    ans = f"{o['解消']['基準']}の{o['語']}"
                    r.update(返事=ans, 種類="回答", 聞き返し=None, 保留の理由=None, 答え直し=dict(o["解消"], 元の行=o["行"]))
                elif o and o["尋ねた"] is None:
                    q = ask_text(o)
                    o["尋ねた"] = dict(時="問い", 行の後=len(lines))
                    r.update(返事=q, 聞き返し=q)
                elif o:
                    r.update(返事=B.DUNNO, 聞き返し=None, 保留の理由="開いた問いが未解決（尋ね済み）")
                r.update(開いた問い=_copy(opens))
                out.append(r)
        return opens, out

    def day(self, mind, steps):
        new, replies = super().day(mind, [s for s in steps if CHANCE not in s])
        return new, self._walk(mind, steps, replies)[1]

    def open_state(self, mind, steps):
        """今の開いた問い（読むだけ。台本も持ち越しも変えない）。"""
        _, replies = super().day(mind, [s for s in steps if CHANCE not in s])
        return _copy(self._walk(mind, steps, replies)[0])


def _copy(opens):
    return [dict(o, 候補=[c["句"] for c in o["候補"]]) for o in opens]


def chance(bot):
    """外から発話の機会を与える（本文ではない）。→ その機会の出力。"""
    bot.today.append({CHANCE: True})
    return bot._run()[1][-1]


B.register(NAME, OpenCore)
