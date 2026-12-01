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
段 3（run133。「今、話題が戻ったか・新しいか・続きか」を、印無しの数で決められるか。閾は置かず、分けられる割合で読む）:
  start_kind(dialogues)   場面の初めごとに、手掛かりと過去の場面の一番大きい近さを取り、戻りの場面と新しい話題の場面を分けられる割合（半々 = .5）。
                          後ろの場面ほど戻りが多く、候補も多いので、比べ役を 2 つ置く: 過去の場面の数だけで分ける / 手掛かりを別の問いの物に替える。
                          境を 1 つ置いた時の誤り（一番良い境。上の限り）: 誤って戻りとした・戻り先を取り違えた / 誤って新しいとした。
  boundary(dialogues)     発話の間ごとに、前の B 発話と後の B 発話の近さを取り、場面の切れ目と、場面の途中を分けられる割合（近さが低い方を切れ目と見る）。
段 4（run134。切れ目・新しい話題を、文字の重なり以外で拾えるか。辞書や決まりの書き足しは無い）:
  cue_novelty(dialogues)   新しさの量: 後の B 発話の文字 2 つ組の内、その対話でそれまでに出ていない組の割合。切れ目と途中、新しい話題の場面と戻りの場面を、分けられる割合。
                           対話の後ろほど新しい組は減るので、比べ役に「発話の位置だけで分ける」を置く。
  cue_edges(dialogues)     発話の頭と終わりの文字 2 つ組だけを見る。他の対話で「切れ目の初めの発話」に出やすかった組かどうか（数えの比。話題の印を学びに使う。当てる対話は抜く）。
  cue_speaker(dialogues, speakers)   話し手が直前の発話と替わったか、だけで、切れ目と途中を分けられる割合。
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


def _auc(pos, neg):
    """pos の値が neg の値を上回る割合（同点は半分）。並べ替えて数える。"""
    if not len(pos) or not len(neg):
        return None
    neg = np.sort(np.asarray(neg, dtype=np.float64))
    pos = np.asarray(pos, dtype=np.float64)
    lo, hi = np.searchsorted(neg, pos, side="left"), np.searchsorted(neg, pos, side="right")
    return round(float(np.mean((lo + 0.5 * (hi - lo)) / len(neg))), 4)


def start_kind(dialogues):
    G = [[K.grams(t) for _, t in dlg] for dlg in dialogues]
    items = []
    for d, dlg in enumerate(dialogues):
        sc = scenes([t for t, _ in dlg])
        w = idf_of([g for e, gs in enumerate(G) if e != d for g in gs])
        rep = {READS[0]: [_sum(G[d], a, b) for _, a, b in sc], READS[1]: [_sum(G[d], a, b, w) for _, a, b in sc]}
        for k in range(1, len(sc)):
            _, a, b = sc[k]
            good = [j for j in range(k) if sc[j][0] == sc[k][0]]
            cue = {(r, B): _sum(G[d], a, b if B is None else min(a + B, b), None if r == READS[0] else w) for r in READS for B in BLOCKS}
            items.append(dict(k=k, good=good, cue=cue, cand={r: rep[r][:k] for r in READS}))
    n = len(items)
    sh = golden_shift(n)
    re = [bool(it["good"]) for it in items]
    out = dict(場面の初め=n, 戻り=sum(re), 新しい話題=n - sum(re), 過去の場面の数だけで分ける=_auc([it["k"] for it, z in zip(items, re) if z], [it["k"] for it, z in zip(items, re) if not z]), 読み方ごと=[])
    for r in READS:
        for B in BLOCKS:
            best, hit, null = [], [], []
            for i, it in enumerate(items):
                sims = [K.cos(it["cue"][(r, B)], c) for c in it["cand"][r]]
                top = _top(sims)
                best.append(sims[top])
                hit.append(top in it["good"])
                null.append(max(K.cos(items[sh[i]]["cue"][(r, B)], c) for c in it["cand"][r]))
            cuts, cut = sorted(set(best)) + [float("inf")], None
            for c in cuts:
                merge = sum(1 for v, h in zip(best, hit) if v >= c and not h)
                split = sum(1 for v, z in zip(best, re) if v < c and z)
                if cut is None or merge + split < cut[0] + cut[1]:
                    cut = (merge, split)
            out["読み方ごと"].append({"読み方": f"{r}・手掛かり {'場面の全部' if B is None else str(B) + ' 発話'}", "戻りと新しい話題を分けられる割合": _auc([v for v, z in zip(best, re) if z], [v for v, z in zip(best, re) if not z]),
                                  "確かめの世界": _auc([v for v, z in zip(null, re) if z], [v for v, z in zip(null, re) if not z]),
                                  "一番良い境での誤り": {"誤って戻りとした・戻り先を取り違えた": cut[0], "誤って新しいとした": cut[1], "場面の初め": n}})
    return out


def boundary(dialogues, widths=(1, 3, 5)):
    G = [[K.grams(t) for _, t in dlg] for dlg in dialogues]
    out = []
    for r in READS:
        for B in widths:
            cut, mid = [], []
            for d, dlg in enumerate(dialogues):
                tags = [t for t, _ in dlg]
                w = None if r == READS[0] else idf_of([g for e, gs in enumerate(G) if e != d for g in gs])
                for s in range(B, len(tags) - B + 1):
                    v = -K.cos(_sum(G[d], s - B, s, w), _sum(G[d], s, s + B, w))
                    (cut if tags[s] != tags[s - 1] else mid).append(v)
            out.append({"読み方": f"{r}・前後 {B} 発話", "切れ目": len(cut), "場面の途中": len(mid), "切れ目と途中を分けられる割合": _auc(cut, mid)})
    return out


def cue_novelty(dialogues, widths=(1, 3, 5)):
    out = dict(切れ目=[], 新しい話題=[])
    G = [[K.grams(t) for _, t in dlg] for dlg in dialogues]
    for B in widths:
        cut, mid, pc, pm, new, re, pn, pr = [], [], [], [], [], [], [], []
        for d, dlg in enumerate(dialogues):
            tags = [t for t, _ in dlg]
            seen_g, seen_t = set(), set()
            for s in range(len(tags)):
                if s >= 1 and s + B <= len(tags):
                    nxt = _sum(G[d], s, s + B)
                    tot = sum(nxt.values())
                    v = sum(c for x, c in nxt.items() if x not in seen_g) / tot if tot else 0.0
                    pos = s / len(tags)
                    if tags[s] != tags[s - 1]:
                        cut.append(v), pc.append(-pos)
                        (re if tags[s] in seen_t else new).append(v)
                        (pr if tags[s] in seen_t else pn).append(-pos)
                    else:
                        mid.append(v), pm.append(-pos)
                seen_g.update(G[d][s])
                seen_t.add(tags[s])
        out["切れ目"].append({"後の発話": B, "切れ目": len(cut), "途中": len(mid), "分けられる割合": _auc(cut, mid), "位置だけ（前ほど切れ目と見る）": _auc(pc, pm)})
        out["新しい話題"].append({"後の発話": B, "新しい話題": len(new), "戻り": len(re), "分けられる割合": _auc(new, re), "位置だけ（前ほど新しいと見る）": _auc(pn, pr)})
    return out


def _edges(text):
    t = "".join(text.split())
    return ("頭:" + t[:2], "尾:" + t[-2:]) if t else ()


def cue_edges(dialogues):
    """→ 頭だけ / 終わりだけ / 両方 の、切れ目と途中を分けられる割合。点 = log((切れ目での数 + 1) ÷ (途中での数 + 1)) の足し（他の対話で数える）。"""
    from collections import Counter as C
    stats = []
    for dlg in dialogues:
        tags = [t for t, _ in dlg]
        c, m = C(), C()
        for s in range(1, len(tags)):
            (c if tags[s] != tags[s - 1] else m).update(_edges(dlg[s][1]))
        stats.append((c, m))
    out = {}
    for name, keep in (("頭の 2 文字", "頭"), ("終わりの 2 文字", "尾"), ("両方", "頭尾")):
        cut, mid = [], []
        for d, dlg in enumerate(dialogues):
            c, m = C(), C()
            for e, (c2, m2) in enumerate(stats):
                if e != d:
                    c.update(c2), m.update(m2)
            nc, nm = sum(c.values()) + 1, sum(m.values()) + 1
            tags = [t for t, _ in dlg]
            for s in range(1, len(tags)):
                v = sum(float(np.log(((c[x] + 1) / nc) / ((m[x] + 1) / nm))) for x in _edges(dlg[s][1]) if x[0] in keep)
                (cut if tags[s] != tags[s - 1] else mid).append(v)
        out[name] = dict(切れ目=len(cut), 途中=len(mid), 分けられる割合=_auc(cut, mid))
    return out


def cue_speaker(dialogues, speakers):
    cut, mid = [], []
    for dlg, sp in zip(dialogues, speakers):
        tags = [t for t, _ in dlg]
        for s in range(1, len(tags)):
            (cut if tags[s] != tags[s - 1] else mid).append(1.0 if sp[s] != sp[s - 1] else 0.0)
    f = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    return dict(切れ目=len(cut), 途中=len(mid), 切れ目で話し手が替わる割合=f(cut), 途中で話し手が替わる割合=f(mid), 分けられる割合=_auc(cut, mid))
