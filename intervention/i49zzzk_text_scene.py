"""I49zzzk: 場面の 2 択を、ラベルを見ずに文だけで選ぶ（文字の並びの重なりで数える、比べ役。未確定の試し）。

I49zzzj（90 節）では、ラベルの段で表が解けてしまった。難しさは文から読む所に有る。波で読む前に、
「文字の並びが重なるか」だけでどこまで当たるかを比べ役として数えておく。辞書も、語の切り出しも、ラベルも使わない。
入力は、その時点までの文（履歴の文）と、2 つの候補の文だけ（研究担当の案: 未来の情報と正解の状態を渡さない）。

文の表し方: 文字 2 つの並び（バイグラム）の数え。近さは、数えの cos。
読み方（候補 A と B のどちらが続きかを選ぶ。同じ点なら同点で、半分の当たり）:
  前の行だけ（文）      履歴の最後の行と、候補の近さ
  履歴の全部（文）      履歴の各行と候補の近さを、薄めて足した物（最後の行を 1、1 行さかのぼるごとに 0.5 ** (1 / half)）
  束を引く（文）        最後の行に一番近い前の行を 1 つ引き、その行と候補の近さ（90 節の「手掛かりで束を引く」の文の版）
  合図と束（文）        前の行だけ と 束を引く の平均
  束を引く・差（文）    最後の行に一番近い前の行ではなく、「最後の行と、その 1 つ前の行との違い」に一番近い前の行を引く。
                        最後の行に両方の場面の語が出る時（言うだけ）に、今の場面に無い方へ引かれるかを見る比べ役
確かめの世界: 候補の文を、他の問いの候補の文と入れ替えた表（黄金比の歩み）では、どの読み方も .5 の近くになるはず。

手で置いた物: 文字 2 つという粒、cos、半減期、引く行を 1 つにする事。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

HALF = 1.0
NAMES = ("前の行だけ（文）", "履歴の全部（文）", "束を引く（文）", "合図と束（文）", "束を引く・差（文）")
PHI = (5 ** 0.5 - 1) / 2


def grams(text):
    t = "".join(text.split())
    return Counter(t[i:i + 2] for i in range(len(t) - 1))


def cos(a, b):
    if not a or not b:
        return 0.0
    num = sum(v * b.get(k, 0) for k, v in a.items())
    den = (sum(v * v for v in a.values()) * sum(v * v for v in b.values())) ** 0.5
    return float(num / den) if den > 0 else 0.0


def minus(a, b):
    """a に有って b に無い分（数えの差の正の所）。"""
    return Counter({k: v - b.get(k, 0) for k, v in a.items() if v > b.get(k, 0)})


def pull(key, lines):
    """key に一番近い行の番号（同じなら新しい方）。行が無ければ None。"""
    best, at = -1.0, None
    for j, g in enumerate(lines):
        c = cos(key, g)
        if c >= best:
            best, at = c, j
    return at


def scores(hist, cand, half=HALF):
    """hist: 履歴の文の数え（古い順）。cand: 候補の文の数え。→ 読み方ごとの点。"""
    last, before = hist[-1], hist[:-1]
    w = 0.5 ** ((len(hist) - 1 - np.arange(len(hist))) / float(half))
    s = {NAMES[0]: cos(cand, last), NAMES[1]: float(sum(x * cos(cand, g) for x, g in zip(w, hist)) / w.sum())}
    j = pull(last, before)
    s[NAMES[2]] = None if j is None else cos(cand, before[j])
    s[NAMES[3]] = None if j is None else (s[NAMES[0]] + s[NAMES[2]]) / 2
    k = pull(minus(last, before[-1]), before[:-1]) if len(before) >= 2 and minus(last, before[-1]) else None
    s[NAMES[4]] = s[NAMES[2]] if k is None else cos(cand, before[k])
    return s


def measure(qs, half=HALF, detail=None):
    """qs: i49zzzj_scene.read_items の問い（行に「文」が有る物）。→ 条件ごとの当たり。"""
    conds = sorted({q["条件"] for q in qs})
    hit = {n: {c: [] for c in conds} for n in NAMES}
    tie = {n: 0 for n in NAMES}
    for q in qs:
        H = [grams(ln["文"]) for ln in q["履歴"]]
        sa, sb = scores(H, grams(q["候補"]["A"]["文"]), half), scores(H, grams(q["候補"]["B"]["文"]), half)
        for n in NAMES:
            a, b = sa[n], sb[n]
            if a is None or b is None or a == b:
                tie[n] += 1
                hit[n][q["条件"]].append(0.5)
                if detail is not None:
                    detail.setdefault(n, {})[q["問"]] = 0.5
            else:
                hit[n][q["条件"]].append(float(("A" if a > b else "B") == q["正解"]))
                if detail is not None:                      # 問ごとの当たり（対の採点に使う）
                    detail.setdefault(n, {})[q["問"]] = hit[n][q["条件"]][-1]
    n_ = len(qs)
    out = dict(問の数=n_, 当てずっぽう=0.5, 半減期=half, 条件=conds, 条件ごとの問=[len(hit[NAMES[0]][c]) for c in conds],
               揺れ=round(float(0.5 / np.sqrt(n_)), 4) if n_ else None, 読み方={})
    for n in NAMES:
        allq = [x for c in conds for x in hit[n][c]]
        out["読み方"][n] = dict(当たり=round(float(np.mean(allq)), 4), 同点=tie[n], 条件ごと={c: round(float(np.mean(hit[n][c])), 4) for c in conds})
    return out


def swapped(qs):
    """確かめの世界: 候補の文を、黄金比の歩みで選んだ他の問いの候補の文と入れ替える（正解の印はそのまま）。"""
    n = len(qs)
    out = []
    for i, q in enumerate(qs):
        j = (i + 1 + int(np.floor((i + 1) * PHI * n))) % n
        if j == i:
            j = (i + 1) % n
        o = qs[j]
        flip = (i % 2) == 1                                  # 入れ替える時に A と B も交互に入れ替える
        A, B = (o["候補"]["B"], o["候補"]["A"]) if flip else (o["候補"]["A"], o["候補"]["B"])
        out.append(dict(q, 候補=dict(A=A, B=B)))
    return out
