"""I49zzzm: 名詞の「使われ方」（係る先の語と助詞）から、その名詞が後の文でも話題に残るかを、数えから学ぶ（未確定の試し）。

92 節で、「言っただけ」と「動いた」をかぎ括弧のような外側の形で分ける決まりは、材料を替えると崩れた。
ここでは決まりを置かず、物語の文の並びから数える。教える印は無い（次の文に同じ名詞がまた出るか、だけを見る）。

学ぶ:
  文の中の名詞（NOUN・PROPN）ごとに、使われ方 = (係る先の語の見出し語, 名詞に付く助詞) を取る。
  その名詞の見出し語が、同じ作品の次の K 文の内容語にまた出たら「残った」と数える。
  使われ方ごとに (出た数, 残った数) をためる。細かい順に 3 段: (係る先, 助詞) → (助詞) → 全部。
  残る割合は、上の段の割合へ m 個ぶん寄せて滑らかにする: (残った数 + m × 上の段の割合) / (出た数 + m)。
使う:
  重み = その使われ方の残る割合 ÷ 全部の割合。1 より大きければ「後にも残りやすい使われ方」。
  場面の 2 択（I49zzzj の表）で、合図の行（履歴の最後の行）の鍵を作る時に、名詞の数えにこの重みを掛ける。
  名詞でない内容語と、使われ方が取れない名詞は、重み 1。履歴のほかの行と候補は、重みを掛けない。
  読み方は I49zzzk・I49zzzl と同じ 3 つ（前の行だけ、履歴の全部、束を引く）。近さは見出し語の数えの cos。
  重みの効きを強める指数 power も並べる（重み ** power。0 なら重み無しと同じ）。

conllu の列: 番号、語、見出し語、UPOS、品詞の細かい印、_、係る先の番号、係り方、_、_。作品の境目は「# newdoc」。
手で置いた物: K（次の何文を見るか）、m（寄せる強さ）、使う品詞、段の作り、power の並び、半減期。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

CONTENT = ("NOUN", "PROPN", "VERB", "ADJ")
NOUNS = ("NOUN", "PROPN")
READS = ("前の行だけ", "履歴の全部", "束を引く")
K_NEXT = 3
M = 10.0
HALF = 0.5
ALL = ("全",)


def read_sents(path):
    """conllu → (作品の番号, sent_id か None, 語の並び) を順に出す。語 = (番号, 語, 見出し語, UPOS, 係る先, 係り方)。"""
    doc, sid, toks = 0, None, []
    with open(path, encoding="utf-8") as f:
        for raw in f:
            ln = raw.rstrip("\n")
            if ln.startswith("# newdoc"):
                doc += 1
            elif ln.startswith("# sent_id = "):
                sid = ln[len("# sent_id = "):].strip()
            elif not ln:
                if toks:
                    yield doc, sid, toks
                sid, toks = None, []
            elif not ln.startswith("#"):
                c = ln.split("\t")
                if len(c) >= 8 and c[0].isdigit():
                    toks.append((int(c[0]), c[1], c[2], c[3], int(c[6]) if c[6].isdigit() else 0, c[7].lower()))
    if toks:
        yield doc, sid, toks


def uses(toks):
    """文の中の名詞 → [(見出し語, 係る先の見出し語 か None, 助詞 か None)]。助詞は、名詞に case で係る初めの ADP。"""
    by = {t[0]: t for t in toks}
    case = {}
    for t in toks:
        if t[5] == "case" and t[3] == "ADP" and t[4] not in case:
            case[t[4]] = t[2]
    out = []
    for t in toks:
        if t[3] in NOUNS:
            h = by.get(t[4])
            out.append((t[2], h[2] if h is not None and h[3] in CONTENT + ("AUX",) else None, case.get(t[0])))
    return out


def keys(head, part):
    ks = []
    if head is not None and part is not None:
        ks.append(("組", head, part))
    if part is not None:
        ks.append(("助", part))
    ks.append(ALL)
    return ks


def learn(sents, k_next=K_NEXT, shift=0):
    """sents: read_sents の出す物（または同じ形の並び）。→ {鍵: [出た数, 残った数]}。
    shift > 0 なら確かめ用: 次の文の代わりに、shift 文だけ先の文を見る（同じ名詞がまた出るのは、たまたまだけ）。"""
    cnt = {}
    buf = []                                                # (作品, 使われ方, 内容語の集まり)
    for doc, _, toks in sents:
        buf.append((doc, uses(toks), {t[2] for t in toks if t[3] in CONTENT}))
    for i, (doc, us, _) in enumerate(buf):
        nxt = set()
        for j in range(i + 1 + shift, min(len(buf), i + 1 + shift + k_next)):
            if shift == 0 and buf[j][0] != doc:
                break
            nxt |= buf[j][2]
        if i + 1 + shift >= len(buf) or (shift == 0 and buf[i + 1][0] != doc):
            continue                                        # 次の文が無い所は数えない
        for lemma, head, part in us:
            stay = lemma in nxt
            for key in keys(head, part):
                c = cnt.setdefault(key, [0, 0])
                c[0] += 1
                c[1] += stay
    return cnt


def rate(cnt, head, part, m=M):
    """滑らかにした残る割合。上の段（粗い方）から順に寄せる。"""
    r = None
    for key in reversed(keys(head, part)):
        n, s = cnt.get(key, (0, 0))
        r = (s / n if n else 0.0) if r is None else (s + m * r) / (n + m)
    return r


def weight(cnt, head, part, m=M):
    base = rate(cnt, None, None, m)
    return rate(cnt, head, part, m) / base if base > 0 else 1.0


def line_count(toks, cnt=None, power=1.0, m=M):
    """行の語の並び → 見出し語の数え。cnt を渡すと、名詞に重みを掛ける（鍵を作る時だけ使う）。"""
    c = Counter()
    w = {}
    if cnt is not None and power:
        for lemma, head, part in uses(toks):
            if head is not None or part is not None:
                w.setdefault(lemma, []).append(weight(cnt, head, part, m) ** power)
    seen = Counter()
    for t in toks:
        if t[3] in CONTENT:
            ws = w.get(t[2]) if t[3] in NOUNS else None
            c[t[2]] += ws[min(seen[t[2]], len(ws) - 1)] if ws else 1.0
            seen[t[2]] += 1
    return c


def cos(a, b):
    if not a or not b:
        return 0.0
    num = sum(v * b.get(k, 0) for k, v in a.items())
    den = (sum(v * v for v in a.values()) * sum(v * v for v in b.values())) ** 0.5
    return float(num / den) if den > 0 else 0.0


def scores(before, key, cand, half=HALF):
    lines = before + [key]
    w = 0.5 ** ((len(lines) - 1 - np.arange(len(lines))) / float(half))
    s = {"前の行だけ": cos(cand, key), "履歴の全部": float(sum(x * cos(cand, g) for x, g in zip(w, lines)) / w.sum())}
    best, at = -1.0, None
    for j, g in enumerate(before):
        c = cos(key, g)
        if c >= best:
            best, at = c, j
    s["束を引く"] = None if at is None else cos(cand, before[at])
    return s


def measure(qs, toks_of, cnt, powers=(0.0, 1.0, 2.0, 4.0), half=HALF, m=M):
    """qs: i49zzzj_scene.read_items の問い。toks_of(問, 役, 行) → 語の並び（read_sents の形）。"""
    conds = sorted({q["条件"] for q in qs})
    names = [f"{r}・重み {p:g}" for p in powers for r in READS]
    hit = {n: {c: [] for c in conds} for n in names}
    tie = {n: 0 for n in names}
    for q in qs:
        T = [toks_of(q["問"], "履歴", i + 1) for i in range(len(q["履歴"]))]
        before = [line_count(t) for t in T[:-1]]
        A, B = line_count(toks_of(q["問"], "候補A", 0)), line_count(toks_of(q["問"], "候補B", 0))
        for p in powers:
            key = line_count(T[-1], cnt, p, m)
            sa, sb = scores(before, key, A, half), scores(before, key, B, half)
            for r in READS:
                n = f"{r}・重み {p:g}"
                a, b = sa[r], sb[r]
                if a is None or b is None or a == b:
                    tie[n] += 1
                    hit[n][q["条件"]].append(0.5)
                else:
                    hit[n][q["条件"]].append(float(("A" if a > b else "B") == q["正解"]))
    n_ = len(qs)
    out = dict(問の数=n_, 当てずっぽう=0.5, 半減期=half, 条件=conds, 揺れ=round(float(0.5 / np.sqrt(n_)), 4) if n_ else None, 読み方={})
    for n in names:
        allq = [x for c in conds for x in hit[n][c]]
        out["読み方"][n] = dict(当たり=round(float(np.mean(allq)), 4), 同点=tie[n], 条件ごと={c: round(float(np.mean(hit[n][c])), 4) for c in conds})
    return out
