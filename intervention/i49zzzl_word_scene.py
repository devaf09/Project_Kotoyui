"""I49zzzl: 場面の 2 択を、文を語に切って、語の属性の向きで選ぶ（I49zzzk の文字の重なりとの比べ。未確定の試し）。

91 節で、文字の重なりだけの比べ役は「場所を言っただけ」で外れた。ここでは文を語（見出し語）に切り、
  見出し語   同じ見出し語が出たか（語の数えの cos）。文字の重なりの、語の版
  属性       内容語の板の属性の向き（I49m の AttrBase）を足した物の cos。違う語でも、近い語なら合う
  両方       上の 2 つの平均
で近さを測る。語に切るのは係り受けの道具（GiNZA）の結果（conllu）で、ラベルは使わない。
使う語は、UPOS が NOUN・PROPN・VERB・ADJ の語。

合図の行（履歴の最後の行）から鍵を作る時の、語の選び方も比べる:
  全部の語       行の内容語を全部
  かぎの外       かぎ括弧「」の外（地の文）の内容語だけ。外に内容語が無ければ、全部の語
                 （口にしただけの語より、地の文の語を信じる、という決まり。手で置いた物）
読み方は I49zzzk と同じ 3 つ: 前の行だけ、履歴の全部（薄めて足す）、束を引く（鍵に一番近い前の行を引き、その行と候補の近さ）。
語の選び方は、合図の行の鍵にだけ使う。履歴のほかの行と候補は、全部の語。

行の持ち方: line = dict(語=[(見出し語, UPOS, かぎの中か)]、…)。conllu から read_conllu で作る。
手で置いた物: 使う品詞、かぎ括弧の決まり、半減期、引く行を 1 つにする事、見出し語と属性を等しく混ぜる事。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

CONTENT = ("NOUN", "PROPN", "VERB", "ADJ")
KINDS = ("見出し語", "属性", "両方")
PICKS = ("全部の語", "かぎの外")
READS = ("前の行だけ", "履歴の全部", "束を引く")
HALF = 0.5
NAMES = tuple(f"{r}・{k}・{p}" for k in KINDS for p in PICKS for r in READS)


def read_conllu(path):
    """conllu → {sent_id: [(見出し語, UPOS, かぎの中か)]}（内容語だけ）。"""
    out, sid, toks, inq = {}, None, [], False
    with open(path, encoding="utf-8") as f:
        for raw in list(f) + [""]:
            ln = raw.rstrip("\n")
            if ln.startswith("# sent_id = "):
                sid, toks, inq = ln[len("# sent_id = "):].strip(), [], False
            elif ln and not ln.startswith("#"):
                c = ln.split("\t")
                if len(c) < 4 or not c[0].isdigit():
                    continue
                if c[1] == "「":
                    inq = True
                elif c[1] == "」":
                    inq = False
                elif c[3] in CONTENT:
                    toks.append((c[2], c[3], inq))
            elif not ln and sid is not None:
                out[sid] = toks
                sid = None
    return out


def sent_id(q, role, row):
    return f"{q}|{role}|{row}"


def pick(toks, how):
    if how == "かぎの外":
        out = [t for t in toks if not t[2]]
        if out:
            return out
    return toks


class Rep:
    """語の並び → (見出し語の数え, 属性の向き)。attr_of は (見出し語, UPOS) → 向き か None。"""

    def __init__(self, attr_of=None):
        self.attr_of = attr_of
        self.memo = {}

    def of(self, toks):
        cnt = Counter(t[0] for t in toks)
        vec = None
        if self.attr_of is not None:
            for t in toks:
                key = (t[0], t[1])
                if key not in self.memo:
                    v = self.attr_of(key)
                    if v is not None:
                        v = np.real(np.asarray(v)).astype(np.float32)   # 属性の向きは実の強さ（虚の所は 0）
                        n = float(np.linalg.norm(v))
                        v = v / n if n > 0 else None
                    self.memo[key] = v
                v = self.memo[key]
                if v is not None:
                    vec = v.copy() if vec is None else vec + v
        return cnt, vec


def cos_cnt(a, b):
    if not a or not b:
        return 0.0
    num = sum(v * b.get(k, 0) for k, v in a.items())
    den = (sum(v * v for v in a.values()) * sum(v * v for v in b.values())) ** 0.5
    return float(num / den) if den > 0 else 0.0


def cos_vec(a, b):
    if a is None or b is None:
        return 0.0
    den = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float(a @ b / den) if den > 0 else 0.0


def near(x, y, kind):
    if kind == "見出し語":
        return cos_cnt(x[0], y[0])
    if kind == "属性":
        return cos_vec(x[1], y[1])
    return (cos_cnt(x[0], y[0]) + cos_vec(x[1], y[1])) / 2


def scores(hist, key, cand, kind, half=HALF):
    """hist: 履歴の行の表し（古い順、最後の行も全部の語）。key: 合図の行から作った鍵の表し。cand: 候補の表し。"""
    before = hist[:-1]
    w = 0.5 ** ((len(hist) - 1 - np.arange(len(hist))) / float(half))
    lines = before + [key]
    s = {"前の行だけ": near(cand, key, kind), "履歴の全部": float(sum(x * near(cand, g, kind) for x, g in zip(w, lines)) / w.sum())}
    best, at = -1.0, None
    for j, g in enumerate(before):
        c = near(key, g, kind)
        if c >= best:
            best, at = c, j
    s["束を引く"] = None if at is None else near(cand, before[at], kind)
    return s, at


def measure(qs, toks_of, attr_of=None, half=HALF):
    """qs: i49zzzj_scene.read_items の問い。toks_of(問, 役, 行) → 語の並び。→ 条件ごとの当たり。"""
    rep = Rep(attr_of)
    conds = sorted({q["条件"] for q in qs})
    hit = {n: {c: [] for c in conds} for n in NAMES}
    tie = {n: 0 for n in NAMES}
    words, have = set(), set()
    for q in qs:
        T = [toks_of(q["問"], "履歴", i + 1) for i in range(len(q["履歴"]))]
        TA, TB = toks_of(q["問"], "候補A", 0), toks_of(q["問"], "候補B", 0)
        for t in [x for L in T + [TA, TB] for x in L]:
            words.add((t[0], t[1]))
        H = [rep.of(t) for t in T]
        A, B = rep.of(TA), rep.of(TB)
        for p in PICKS:
            key = rep.of(pick(T[-1], p))
            for k in KINDS:
                sa, _ = scores(H, key, A, k, half)
                sb, _ = scores(H, key, B, k, half)
                for r in READS:
                    n = f"{r}・{k}・{p}"
                    a, b = sa[r], sb[r]
                    if a is None or b is None or a == b:
                        tie[n] += 1
                        hit[n][q["条件"]].append(0.5)
                    else:
                        hit[n][q["条件"]].append(float(("A" if a > b else "B") == q["正解"]))
    have = {w for w in words if rep.memo.get(w) is not None}
    n_ = len(qs)
    out = dict(問の数=n_, 当てずっぽう=0.5, 半減期=half, 条件=conds, 条件ごとの問=[len(hit[NAMES[0]][c]) for c in conds],
               揺れ=round(float(0.5 / np.sqrt(n_)), 4) if n_ else None, 語の種類=len(words), 属性の有る語=len(have), 読み方={})
    for n in NAMES:
        allq = [x for c in conds for x in hit[n][c]]
        out["読み方"][n] = dict(当たり=round(float(np.mean(allq)), 4), 同点=tie[n], 条件ごと={c: round(float(np.mean(hit[n][c])), 4) for c in conds})
    return out
