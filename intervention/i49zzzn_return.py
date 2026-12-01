"""I49zzzn 段 2: 人が話した話し合いで、「戻った話題を見分ける」を、場面を単位にして数える（研究担当の返事 Q10 = 掲示板 #54。未確定の試し。数えだけ）。

run96（94 節）は「次の発話を選ぶ」問いで、先を予測する事と、戻った話題を見分ける事が混ざっていた。外れの候補は対話の後ろから取っていた。ここでは問いを分け、候補は全部、同じ対話の過去から取る。
対話 = [(話題の印, 発話の文)]。場面 = 同じ印が続く区間。印は、問いを作る所と採点にだけ使う。読み方に渡すのは文だけ。
問い: 場面 k が「前にも出た話題」の時（戻り）。手掛かり = 場面 k の初めの B 発話（B = 1 / 3 / 場面の全部）。候補 = それより前の場面の全部。正解 = 同じ話題の場面（幾つ有っても良い）。
読み方（手掛かりと、候補の場面の近さ）:
  文字の数え         文字 2 つ組の数えを場面ごとに足した物の cos
  文字の数え・珍しさ   組ごとに log(発話の数 ÷ その組を持つ発話の数) を掛ける（数えるのは、他の対話の発話だけ。その対話の先を見ない）
数える物:
  一位が正解の割合、当てずっぽう（正解の場面の数 ÷ 候補の数 の平均）
  場所だけの比べ役（文を見ない）: 2 つ前の場面 / 一番長い場面 / 一番古い場面 を選んだ時の当たり。A → B → A の形が多ければ「2 つ前」が強い
  正解が 2 つ前に有る問いと、無い問い（遠くへ戻る）に分けた数
  確かめの世界: 手掛かりを、別の問い（黄金比の歩みでずらした先）の物と入れ替える。文と場面の結び付きが切れるので、残るのは候補の側の片寄り（長い場面が選ばれやすい等）だけ
  2 択: 正解（一番近い過去の同じ話題の場面）対 直前の場面 / 対 それ以外の過去の外れの場面（黄金比の歩みで 1 つ）
乱数は使わない。手で置いた物: 文字 2 つ組、B の並び、場面の表し方（数えの足し）、近さ = cos、複数の印の内の初めの印を使う事（run96 と同じ）。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzk_text_scene as K

PHI = (5 ** 0.5 - 1) / 2
BLOCKS = (1, 3, None)                      # None = 場面の全部
READS = ("文字の数え", "文字の数え・珍しさ")
BASES = ("2 つ前の場面", "一番長い場面", "一番古い場面")


def scenes(tags):
    """→ [(話題, 初めの位置, 終わりの次の位置)]。"""
    out, s = [], 0
    for i in range(1, len(tags) + 1):
        if i == len(tags) or tags[i] != tags[s]:
            out.append((tags[s], s, i))
            s = i
    return out


def questions(tags):
    """→ [dict(k=場面の番号, good=正解の場面の番号の並び)]（戻りの場面だけ）と、場面の並び。"""
    sc = scenes(tags)
    out = []
    for k in range(1, len(sc)):
        good = [j for j in range(k) if sc[j][0] == sc[k][0]]
        if good:
            out.append(dict(k=k, good=good))
    return out, sc


def _sum(gs, a, b, w=None):
    acc = Counter()
    for g in gs[a:b]:
        acc.update(g)
    return acc if w is None else {x: v * w.get(x, w["?"]) for x, v in acc.items()}


def idf_of(others):
    """他の対話の発話の数えの並び → 組ごとの珍しさ（見た事の無い組は「?」= 一番珍しい物と同じ）。"""
    df = Counter(x for g in others for x in g)
    n = max(len(others), 2)
    w = {x: float(np.log(n / v)) for x, v in df.items()}
    w["?"] = float(np.log(n))
    return w


def prepare(dialogues):
    """→ 問いの並び。問い = dict(d=対話, k, good, n=候補の数, cue={(読み方, B): 数え}, cand={読み方: [場面の数え]}, lens=[場面の長さ])。"""
    G = [[K.grams(t) for _, t in dlg] for dlg in dialogues]
    out = []
    for d, dlg in enumerate(dialogues):
        qs, sc = questions([t for t, _ in dlg])
        if not qs:
            continue
        w = idf_of([g for e, gs in enumerate(G) if e != d for g in gs])
        rep = {READS[0]: [_sum(G[d], a, b) for _, a, b in sc], READS[1]: [_sum(G[d], a, b, w) for _, a, b in sc]}
        for q in qs:
            _, a, b = sc[q["k"]]
            cue = {(r, B): _sum(G[d], a, b if B is None else min(a + B, b), None if r == READS[0] else w) for r in READS for B in BLOCKS}
            out.append(dict(d=d, k=q["k"], good=q["good"], n=q["k"], cue=cue, cand={r: rep[r][:q["k"]] for r in READS}, lens=[e - s for _, s, e in sc[:q["k"]]]))
    return out


def golden_shift(n):
    """問いの番号 → 入れ替える先（黄金比の歩み。自分に戻らない）。"""
    s = max(int(PHI * n), 1)
    return [(i + s) % n for i in range(n)] if n > 1 else [0]


def _top(sims):
    return int(np.argmax(sims))                              # 同点は古い方


def measure(qs, detail=False):
    n = len(qs)
    sh = golden_shift(n)
    frac = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    near2 = [q["k"] - 2 in q["good"] for q in qs]
    out = dict(問い=n, 対話=len({q["d"] for q in qs}), 候補の数の真ん中=float(np.median([q["n"] for q in qs])) if qs else None, 当てずっぽう=frac([len(q["good"]) / q["n"] for q in qs]),
               正解が_2_つ前に有る問い=sum(near2), 場所だけの比べ役={}, 読み方ごと=[])
    picks = {BASES[0]: lambda q: max(q["k"] - 2, 0), BASES[1]: lambda q: int(np.argmax(q["lens"])), BASES[2]: lambda q: 0}
    for nm, f in picks.items():
        hit = [f(q) in q["good"] for q in qs]
        out["場所だけの比べ役"][nm] = dict(全体=frac(hit), 正解が_2_つ前に有る=frac([h for h, z in zip(hit, near2) if z]), 無い=frac([h for h, z in zip(hit, near2) if not z]))
    recs = []
    for r in READS:
        for B in BLOCKS:
            hit, null, two_prev, two_far, ranks = [], [], [], [], []
            for i, q in enumerate(qs):
                sims = [K.cos(q["cue"][(r, B)], c) for c in q["cand"][r]]
                top = _top(sims)
                hit.append(top in q["good"])
                best = max(sims[j] for j in q["good"])
                ranks.append(int(sum(s >= best for s in sims)))
                other = qs[sh[i]]["cue"][(r, B)]
                null.append(_top([K.cos(other, c) for c in q["cand"][r]]) in q["good"])
                g = q["good"][-1]
                if q["k"] - 1 != g:
                    two_prev.append(sims[g] > sims[q["k"] - 1] if sims[g] != sims[q["k"] - 1] else 0.5)
                wrong = [j for j in range(q["k"] - 1) if j not in q["good"]]
                if wrong:
                    w = wrong[int((i + 1) * PHI * len(wrong)) % len(wrong)]
                    two_far.append(sims[g] > sims[w] if sims[g] != sims[w] else 0.5)
            name = f"{r}・手掛かり {'場面の全部' if B is None else str(B) + ' 発話'}"
            out["読み方ごと"].append({"読み方": name, "一位が正解": frac(hit), "正解が_2_つ前に有る": frac([h for h, z in zip(hit, near2) if z]), "無い": frac([h for h, z in zip(hit, near2) if not z]),
                                  "確かめの世界": frac(null), "正解の順位の真ん中": float(np.median(ranks)) if ranks else None,
                                  "2 択・対 直前の場面": dict(問い=len(two_prev), 当たり=frac(two_prev)), "2 択・対 離れた外れの場面": dict(問い=len(two_far), 当たり=frac(two_far))})
            recs.append((name, hit, ranks))
    if detail:
        return out, recs
    return out
