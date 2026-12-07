"""200 問の状況波あり／なし（掲示板 #522・#523、試験側の比べ。架空資料）。

入力の 1 問 = {id, lines, question}。lines は文字列で、発話は「…」の中にある。最後の行 = 最後の返答。
候補 = 最後の行より前で「」を持つ行（行番号は 1 始まり）。
波 = 既存の文の鍵（i49zzzzz_reread_context.wave、文字の二つ組の位相、1024 次元）。近さ = Re(vdot)/次元。行の波は行全体（地の文を含む）から作る。
  なし: 問いの波に一番近い候補を「問いの件」とし、その発話をそのまま答えにする（根拠 = 問いの件の行と最後の行）。保留は同点の時だけ。
  あり: 上に、状況波の寄与を一つ足す。最後の返答の行全体（宛先の地の文を含む）の波を、その返答の状況として保存し、候補の波と照らす。
        一番近い候補を「返答の宛先」とする。宛先が問いの件と同じなら、なしと同じ答え。違えば保留（得られた根拠 = 宛先の行と最後の行）。同点も保留。
答えの文を作る所は無い。答え = 選んだ行の「」の中そのまま。採点（gold）はここでは読まない。乱数なし。
手で置いた値: 候補の決め方（最後の行より前の「」を持つ行）、文字の二つ組・1024 次元（既存のまま）、宛先と問いの件が違えば保留、同点は保留。
"""
from __future__ import annotations

import json
import re

import i49zzzzz_reread_context as RC

VERSION = "状況波あり／なし v0.1"
MODES = ("なし", "あり")
HOLD = "保留"
QUOTE = re.compile("「(.*?)」")


def speech(line):
    m = QUOTE.search(line)
    return m.group(1) if m else None


def _best(scores):
    top = max(scores.values())
    hit = [k for k, v in scores.items() if v == top]
    return hit[0] if len(hit) == 1 else None


def decide(item, mode, dims=RC.DIMS):
    lines = item["lines"]
    last = len(lines)
    cands = [i + 1 for i, s in enumerate(lines[:-1]) if speech(s) is not None]
    out = dict(候補=cands, 問いの近さ={}, 宛先の近さ=None, 問いの件=None, 宛先=None)
    if not cands:
        return dict(out, 状態=HOLD, 答え=HOLD, 根拠の行=[])
    q = RC.wave(item["question"], dims)
    w = {c: RC.wave(lines[c - 1], dims) for c in cands}
    qs = {c: RC.near(q, w[c], dims) for c in cands}
    out["問いの近さ"] = {c: round(v, 6) for c, v in qs.items()}
    qb = _best(qs)
    out["問いの件"] = qb
    if mode == MODES[1]:
        r = RC.wave(lines[last - 1], dims)
        rs = {c: RC.near(r, w[c], dims) for c in cands}
        out["宛先の近さ"] = {c: round(v, 6) for c, v in rs.items()}
        ad = _best(rs)
        out["宛先"] = ad
        if qb is None or ad is None or ad != qb:
            got = [ad, last] if ad is not None else [last]
            return dict(out, 状態=HOLD, 答え=HOLD, 根拠の行=got)
    if qb is None:
        return dict(out, 状態=HOLD, 答え=HOLD, 根拠の行=[last])
    return dict(out, 状態="確定", 答え=speech(lines[qb - 1]), 根拠の行=[qb, last])


def run(items, dims=RC.DIMS):
    """→ {id: {方式: 出力}}（入力の順）。"""
    return {it["id"]: {m: decide(it, m, dims) for m in MODES} for it in items}


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(s) for s in f if s.strip()]
