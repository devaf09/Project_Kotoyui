"""I49zzzy: 状態（中断・完了・進行中 など）の言い換えを、文字ではなく語で読めるか（run142 の続き。未確定の試し）。

run142 で、状態の有る言い換えを学びに足しても、別の言い換えは読めなかった。外れる文は、同じ状態のどの例とも文字が重ならない。
ここでは文を語（GiNZA の見出し語と品詞）に切り、語の単位で近さを取る。状態は用言やその後ろに付く語（〜ている、〜終える、〜やめる の類）に出やすい、という見込みを、
読み方を並べて確かめる。語の表を手で作る事はしない（辞書に成るため）。品詞で分けるだけ。
例 = (題材, 文, 状態)。語 = 文ごとの [(見出し語, UPOS)]（記号は除く）。
読み方（READS）:
  文字の数え                 文字 2 つ組の数えの cos（run142 と同じ物。比べ役）
  見出し語・全部の語         全部の語の見出し語の数えの cos
  見出し語・内容語           名詞・固有名詞・動詞・形容詞だけ
  見出し語・用言と付く語     動詞・形容詞・助動詞・接続助詞だけ（題材の名詞を落とす）
  見出し語・題材の語を除く   学びの中で、1 つの題材にしか出ない見出し語を落とす（題材の名前に引かれない様に。評価の文の題材は見ない）
  属性                       内容語の属性の向き（大きさ 1）の和の cos
  属性を入れ替えた           語どうしで属性の向きを入れ替えた物（黄金比の歩み）。属性の中身の比べ役
当て方: 一番近い行 / 群の真ん中（状態ごとに、大きさ 1 にした表し方の和）。同点は、学びの並びで先の物。
切り方: 全部の題材で学ぶ / 評価の文の題材を学びから抜く。
確かめの世界: 学びの状態の印を、黄金比の歩みで並べ替える（当たりは、でたらめの近くに落ちるはず）。
乱数は使わない。手で置いた物: 品詞の分け方、近さ = cos、属性の足し方。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzk_text_scene as K
import i49zzzv_word_gate as G

READS = ("文字の数え", "見出し語・全部の語", "見出し語・内容語", "見出し語・用言と付く語", "見出し語・題材の語を除く", "属性", "属性を入れ替えた")
METHODS = ("一番近い行", "群の真ん中")
CUTS = ("全部の題材で学ぶ", "評価の文の題材を抜く")
CONTENT = ("NOUN", "PROPN", "VERB", "ADJ")
PRED = ("VERB", "ADJ", "AUX", "SCONJ")
SKIP = ("PUNCT", "SYM", "SPACE")


def read_conllu(path):
    """conllu → {sent_id: [(見出し語, UPOS)]}（記号は除く。機能語も残す）。"""
    out, sid, toks = {}, None, []
    with open(path, encoding="utf-8") as f:
        for raw in list(f) + [""]:
            ln = raw.rstrip("\n")
            if ln.startswith("# sent_id = "):
                sid, toks = ln[len("# sent_id = "):].strip(), []
            elif ln and not ln.startswith("#"):
                c = ln.split("\t")
                if len(c) >= 4 and c[0].isdigit() and c[3] not in SKIP:
                    toks.append((c[2], c[3]))
            elif not ln and sid is not None:
                out[sid] = toks
                sid = None
    return out


def _unit(v):
    if v is None:
        return None
    v = np.real(np.asarray(v)).astype(np.float32)
    n = float(np.linalg.norm(v))
    return v / n if n > 0 else None


def attr_tables(all_toks, attr_of):
    """→ ({(見出し語, UPOS): 向き}, 入れ替えた物)。内容語で、属性の有る語だけ。"""
    words = sorted({t for u in all_toks for t in u if t[1] in CONTENT})
    have = [(w, _unit(attr_of(w))) for w in words]
    have = [(w, v) for w, v in have if v is not None]
    own = dict(have)
    if len(have) < 2:
        return own, dict(own)
    perm = G.golden_perm(len(have))
    return own, {have[i][0]: have[int(perm[i])][1] for i in range(len(have))}


def topic_words(rows, toks):
    """学びの中で、1 つの題材にしか出ない見出し語（題材の語と見る）。"""
    seen = {}
    for (d, _, _), u in zip(rows, toks):
        for lem, _ in u:
            seen.setdefault(lem, set()).add(d)
    return {lem for lem, ds in seen.items() if len(ds) == 1}


def rep(text, toks, read, own=None, swapped=None, drop=frozenset()):
    if read == "文字の数え":
        return Counter(K.grams(text))
    if read == "見出し語・全部の語":
        return Counter(t[0] for t in toks)
    if read == "見出し語・内容語":
        return Counter(t[0] for t in toks if t[1] in CONTENT)
    if read == "見出し語・用言と付く語":
        return Counter(t[0] for t in toks if t[1] in PRED)
    if read == "見出し語・題材の語を除く":
        return Counter(t[0] for t in toks if t[0] not in drop)
    tab = own if read == "属性" else swapped
    vs = [tab[t] for t in toks if t in tab]
    return np.sum(vs, axis=0) if vs else None


def cos(a, b):
    if a is None or b is None:
        return 0.0
    if isinstance(a, Counter):
        if not a or not b:
            return 0.0
        num = sum(v * b.get(k, 0) for k, v in a.items())
        den = (sum(v * v for v in a.values()) * sum(v * v for v in b.values())) ** 0.5
        return float(num / den) if den > 0 else 0.0
    den = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float(a @ b / den) if den > 0 else 0.0


def center(reps):
    """大きさ 1 にした表し方の和。"""
    reps = [r for r in reps if r is not None and (len(r) if isinstance(r, Counter) else True)]
    if not reps:
        return None
    if isinstance(reps[0], Counter):
        out = Counter()
        for r in reps:
            n = sum(v * v for v in r.values()) ** 0.5
            for k, v in r.items():
                out[k] += v / n
        return out
    return np.sum([r / np.linalg.norm(r) for r in reps if float(np.linalg.norm(r)) > 0], axis=0)


def guess(train_reps, train_ys, x, method):
    """→ (読んだ状態, 一番の近さ, 手掛かりが有ったか)。学びが空なら (None, 0, False)。"""
    if not train_reps:
        return None, 0.0, False
    if method == "一番近い行":
        sims = [cos(x, r) for r in train_reps]
        j = max(range(len(sims)), key=lambda k: (sims[k], -k))
        return train_ys[j], float(sims[j]), sims[j] > 0
    states = list(dict.fromkeys(train_ys))
    sims = [cos(x, center([r for r, y in zip(train_reps, train_ys) if y == s])) for s in states]
    j = max(range(len(sims)), key=lambda k: (sims[k], -k))
    return states[j], float(sims[j]), sims[j] > 0


def measure(train, train_toks, evals, eval_toks, attr_of=None, add=None, add_toks=None):
    """train・add・evals = [(題材, 文, 状態)]、*_toks = 同じ並びの語。→ dict(まとめ=[...], 行ごと=[...])。文も語も出さない。
    まとめの 1 行 = 読み方 × 当て方 × 切り方 × 学び（元の例だけ / 言い換えを足す）: 当たり、状態ごとの当たり、手掛かりの無かった行、確かめの世界の当たり。"""
    add, add_toks = add or [], add_toks or []
    own, swapped = attr_tables(list(train_toks) + list(add_toks) + list(eval_toks), attr_of) if attr_of is not None else ({}, {})
    states = sorted({y for _, _, y in evals})
    rows = [dict(題材の番号=sorted({d for d, _, _ in evals}).index(d), 正解=y, 語の数=len(u), 読み={}) for (d, _, y), u in zip(evals, eval_toks)]
    summary = []
    for name, tr, tk in (("元の例だけ", list(train), list(train_toks)),) + ((("言い換えを足す", list(train) + list(add), list(train_toks) + list(add_toks)),) if add else ()):
        perm = G.golden_perm(len(tr)) if len(tr) > 1 else [0]
        null_y = [tr[int(perm[i])][2] for i in range(len(tr))]
        for read in READS:
            if read.startswith("属性") and attr_of is None:
                continue
            for cut in CUTS:
                for method in METHODS:
                    got, nulls, blind = [], [], 0
                    for (d, text, y), u in zip(evals, eval_toks):
                        keep = [i for i, x in enumerate(tr) if cut == CUTS[0] or x[0] != d]
                        drop = topic_words([tr[i] for i in keep], [tk[i] for i in keep]) if read == "見出し語・題材の語を除く" else frozenset()
                        R = [rep(tr[i][1], tk[i], read, own, swapped, drop) for i in keep]
                        x = rep(text, u, read, own, swapped, drop)
                        g, _, clue = guess(R, [tr[i][2] for i in keep], x, method)
                        got.append(g)
                        blind += not clue
                        nulls.append(guess(R, [null_y[i] for i in keep], x, method)[0])
                    for r, g in zip(rows, got):
                        r["読み"][f"{read}・{method}・{cut}・{name}"] = g
                    summary.append({"読み方": read, "当て方": method, "切り方": cut, "学び": name, "行": len(evals), "当たり": sum(g == y for g, (_, _, y) in zip(got, evals)),
                                    "状態ごとの当たり": {s: f"{sum(g == s for g, (_, _, y) in zip(got, evals) if y == s)} / {sum(y == s for _, _, y in evals)}" for s in states},
                                    "手掛かりの無かった行": blind, "確かめの世界の当たり": sum(g == y for g, (_, _, y) in zip(nulls, evals))})
    return dict(まとめ=summary, 行ごと=rows, 属性の有る語の種類=len(own))
