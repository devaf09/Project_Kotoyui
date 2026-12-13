"""前の行の候補の接続 v0.1（研究担当 #907、道具の中だけ、通常入口は変えない）。

BOT の核。中身は核「語の性質」（語の性質の経験 v0.1）をそのまま通し、その上に 1 つだけ足す:
  核「語の性質」が、経験から「基準を要る語に基準が無い」と気づいて「何の◯◯？」と聞こうとした時だけ、
  その語が出た行の 1 つ前の行から、基準の候補（357 節の並べ方: 述語に直接付いた名詞と、その一段先の名詞）を集めて、聞き返しを具体的にする。
    候補 0（前の行が無い・名詞が無い）: 元のまま「何の◯◯？」
    候補 1: 「（候補）の◯◯？」
    候補 2: 「（候補）と（候補）のどちらの◯◯？」
    候補 3 以上: 「（候補）、（候補）、…のどれの◯◯？」
  どの場合も種類は保留のまま。断定しない。候補を選ばない（助詞・述語・経路で絞らない。並べる順は、直接の候補、次に一段先の候補）。
  経験が無ければ（気づかなければ）何もしない。同じ行に基準が明示されていれば、核「語の性質」が気づかないので、何もしない。
新しく保存する経験は無い（持ち越しは核「語の性質」のまま）。候補と経路は、返事の欄「前の行の候補」に記すだけ。
手で置いた値: 見るのは 1 つ前の行だけ。足すのは一段だけ。聞き返しの言い回し（上の 4 つ）。しきい値・語の表・助詞の表は無い。
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import kotoyui_bot as B  # noqa: E402
import kotoyui_base_candidate_run as C  # noqa: E402
import kotoyui_word_base_core as W  # noqa: E402

VERSION = "前の行の候補の接続 v0.1"
NAME = "語の性質＋前の行"


def question(cands, word):
    """候補の句の並び → 聞き返しの文。"""
    if not cands:
        return f"{W.WHAT}の{word}？"
    if len(cands) == 1:
        return f"{cands[0]}の{word}？"
    if len(cands) == 2:
        return f"{cands[0]}と{cands[1]}のどちらの{word}？"
    return "、".join(cands) + f"のどれの{word}？"


class PrevBaseCore(W.WordBaseCore):
    def day(self, mind, steps):
        new, out = super().day(mind, steps)
        lines, qi, res = [], 0, []
        for st in steps:
            if "行" in st:
                lines.append(st["行"])
            elif W.ASK not in st:
                r = dict(out[qi])
                qi += 1
                use = r.get("語の性質の使用")
                if use:
                    n, word = use["行"], use["語"]
                    d, s = C.line_candidates(n - 1, lines[n - 2], self.parse) if n >= 2 else ([], [])
                    cands, names = d + s, []
                    for c in cands:
                        if c["句"] not in names:
                            names.append(c["句"])
                    q = question(names, word)
                    r.update(返事=q, 聞き返し=q, 前の行の候補=dict(行=n - 1 if n >= 2 else None, 候補=cands, 句=names, 元の聞き返し=use and f"{W.WHAT}の{word}？"))
                else:
                    r.update(前の行の候補=None)
                res.append(r)
        return new, res


B.register(NAME, PrevBaseCore)
