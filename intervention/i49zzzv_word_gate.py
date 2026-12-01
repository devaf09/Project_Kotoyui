"""I49zzzv: 意味の入口を、手元の語板の属性で小さく確かめる（語だけ。研究担当の組み方 = 掲示板 #52。未確定の試し）。

run125 で、問いと正解の行で文字が重ならない問いは、文字を使う検索では引けなかった。語板の属性（I49m の AttrBase）が入口に成るかを、行の検索に入れる前に、語だけで数える。
ここに有る物:
  coverage(lines, attr)      棚の行の内容語（見出し語）の内、語板に項目が有る割合（種類と延べ。品詞ごと）。
  Vocab(lines, attr)         棚に出た、項目の有る語の表（属性の向き。大きさ 1）。near(語) → 語ごとの近さ。swap=True なら、属性の行き先を語どうしで入れ替えた表（比べ役。黄金比の歩みで決めた並べ替え）。
  reach(queries, lines, vocab, shift)   問いにだけ有る内容語（正解の行に同じ見出し語が無い語）ごとに、正解の行にだけ有る語の内で一番上の物が、棚の語の中で何番目に来るか。
                             語ごとに 4 つに分ける: 項目が無い / 相方の候補が板に無い / 相方が k 位以内 / それより下。shift ≠ 0 なら、問い i の語で 問い i+shift の正解の行を見る（当てずっぽうの時の数）。
語の持ち方: (見出し語, UPOS)。lines は {行の番号: 語の並び}、queries は [dict(id, row, toks)]。
「相方」は人が付けた対ではない（問いの語と、正解の行の語の、どれかが近いかを見るだけ）。なので、ずらした時の数と必ず並べて読む。
  LineAttr(lines, vocab)     段 2: 行の検索に入れる。scores(問いの語, how, weight) → 行ごとの点 = 問いの語ごとに「その行の語の内で一番近い物の近さ」を取り、平均する。
                             how = "全部の語"（同じ見出し語が有れば 1）/ "違う語だけ"（同じ見出し語は見ない = 表記が違う語の属性だけ）/ "同じ見出し語だけ"（属性を使わない比べ役。同じ見出し語が有れば 1、無ければ 0）。weight = "同じ重さ" / "珍しさ"（log(行の数 ÷ その見出し語を持つ行の数)。棚から数える）。
  fuse(a, b)                 2 つの点を、順位の平均で合わせる（重みを手で置かないため。同点は悪い方）。高い方が上。
  pair_reach(pairs, vocab, shift)   段 1 の数え直し: 人が付けた言い換えの対（問いの語 → 本文の語）で、相方が棚の語の中で何番目に来るか。対の両側が内容語 1 つずつの時だけ採点し、
                             句どうしの対・語板に項目が無い対・相方が棚の語に無い対は、採点せずに件数を残す。shift ≠ 0 なら、対 i の問いの語で 対 i+shift の本文の語を見る（当てずっぽう）。
乱数は使わない。手で置いた物: 使う品詞（I49zzzl と同じ）、近さを cos にした事、k = 10、行の点を「一番近い語の平均」にした事、合わせ方を順位の平均にした事。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzs_bind_state as M

PHI = M.PHI
CLASSES = ("項目が無い", "相方の候補が板に無い", "相方が上に来る", "相方が上に来ない")


def _unit(v):
    if v is None:
        return None
    v = np.real(np.asarray(v)).astype(np.float32)
    n = float(np.linalg.norm(v))
    return v / n if n > 0 else None


def coverage(lines, attr):
    """→ dict(全体, 品詞ごと)。それぞれ 種類・項目の有る種類・延べ・項目の有る延べ。"""
    cnt = Counter((t[0], t[1]) for toks in lines.values() for t in toks)
    has = {w: _unit(attr.of(w)) is not None for w in cnt}

    def summ(ws):
        n, tok = len(ws), sum(cnt[w] for w in ws)
        hn, htok = sum(has[w] for w in ws), sum(cnt[w] for w in ws if has[w])
        return dict(種類=n, 項目の有る種類=hn, 種類の割合=round(hn / max(n, 1), 4), 延べ=tok, 項目の有る延べ=htok, 延べの割合=round(htok / max(tok, 1), 4))

    return dict(全体=summ(list(cnt)), 品詞ごと={p: summ([w for w in cnt if w[1] == p]) for p in sorted({w[1] for w in cnt})})


def golden_perm(n):
    """0〜n-1 の並べ替え（黄金比の歩みの値の順。どの番号も自分に戻らない様に 1 つ回す）。"""
    order = np.argsort([(i * PHI) % 1.0 for i in range(1, n + 1)], kind="stable")
    perm = np.empty(n, dtype=np.int64)
    perm[order] = np.roll(order, 1)
    return perm


class Vocab:
    def __init__(self, lines, attr, swap=False):
        seen = {}
        for k in sorted(lines):
            for t in lines[k]:
                seen.setdefault((t[0], t[1]), None)
        self.attr, self.words, vecs = attr, [], []
        for w in seen:
            v = _unit(attr.of(w))
            if v is not None:
                self.words.append(w)
                vecs.append(v)
        self.v = np.asarray(vecs, dtype=np.float32).reshape(len(vecs), -1)
        self.own = self.v                                  # 問いの語の向きは、入れ替えない
        if swap and len(self.words) > 1:
            self.v = self.v[golden_perm(len(self.words))]
        self.ix = {w: i for i, w in enumerate(self.words)}

    def vec(self, word):
        if word in self.ix:
            return self.own[self.ix[word]]
        return _unit(self.attr.of(word))

    def near(self, word):
        v = self.vec(word)
        return None if v is None else self.v @ v


def reach(queries, lines, vocab, shift=0, k=10, detail=False):
    recs = []
    for i, q in enumerate(queries):
        t = queries[(i + shift) % len(queries)]
        line = {(x[0], x[1]) for x in lines[t["row"]]}
        qw = list(dict.fromkeys((x[0], x[1]) for x in q["toks"]))
        line_lem, q_lem = {w[0] for w in line}, {w[0] for w in qw}
        partners = [vocab.ix[w] for w in line if w[0] not in q_lem and w in vocab.ix]
        for w in qw:
            if w[0] in line_lem:
                continue
            sc = vocab.near(w)
            rec = dict(id=q["id"], word=w, rank=None, partner=None)
            if sc is None:
                rec["cls"] = CLASSES[0]
            elif not partners:
                rec["cls"] = CLASSES[1]
            else:
                sc = sc.copy()
                if w in vocab.ix:
                    sc[vocab.ix[w]] = -2.0               # 自分自身は数えない
                best = max(partners, key=lambda j: sc[j])
                rec["rank"] = int(np.sum(sc >= sc[best]))
                rec["partner"] = vocab.words[best]
                rec["cls"] = CLASSES[2] if rec["rank"] <= k else CLASSES[3]
            recs.append(rec)
    if detail:
        return recs
    by_q = {}
    for r in recs:
        by_q.setdefault(r["id"], []).append(r)
    ranks = [r["rank"] for r in recs if r["rank"] is not None]
    return dict(ずらし=shift, k=k, 棚の語の数=len(vocab.words), 問いにだけ有る語=len(recs), 分け={c: sum(r["cls"] == c for r in recs) for c in CLASSES},
                順位の真ん中=float(np.median(ranks)) if ranks else None, 問いの数=len(queries), 問いにだけ有る語を持つ問い=len(by_q),
                相方が上に来る語を持つ問い=sum(any(r["cls"] == CLASSES[2] for r in v) for v in by_q.values()),
                項目の有る語を持たない問い=sum(all(r["cls"] == CLASSES[0] for r in v) for v in by_q.values()))


HOWS = ("全部の語", "違う語だけ", "同じ見出し語だけ")
WEIGHTS = ("同じ重さ", "珍しさ")


class LineAttr:
    def __init__(self, lines, vocab):
        self.vocab, self.keys = vocab, sorted(lines)
        nv = len(vocab.words)
        width = max(max((len(lines[k]) for k in self.keys), default=1), 1)
        self.pad = np.full((len(self.keys), width), nv, dtype=np.int64)       # nv = 空き（点 -1）
        self.lem = []
        for r, k in enumerate(self.keys):
            ws = list(dict.fromkeys((t[0], t[1]) for t in lines[k]))
            self.lem.append({w[0] for w in ws})
            ix = [vocab.ix[w] for w in ws if w in vocab.ix]
            self.pad[r, :len(ix)] = ix
        df = Counter(x for s in self.lem for x in s)
        self.idf = {x: float(np.log(len(self.keys) / v)) for x, v in df.items()}
        self.top = float(np.log(max(len(self.keys), 2)))                      # 棚に無い見出し語の珍しさ（行 1 つ分より上）
        self.by_lem = {}
        for w, i in vocab.ix.items():
            self.by_lem.setdefault(w[0], []).append(i)

    def scores(self, toks, how="全部の語", weight="同じ重さ"):
        assert how in HOWS and weight in WEIGHTS
        out, tot = np.zeros(len(self.keys), dtype=np.float32), 0.0
        for w in dict.fromkeys((t[0], t[1]) for t in toks):
            sc = None if how == "同じ見出し語だけ" else self.vocab.near(w)
            if sc is None and how == "違う語だけ":
                continue
            g = 1.0 if weight == "同じ重さ" else self.idf.get(w[0], self.top)
            tot += g
            if sc is None:
                best = np.zeros(len(self.keys), dtype=np.float32)
            else:
                ext = np.append(sc, np.float32(-1.0))
                ext[self.by_lem.get(w[0], [])] = -1.0                         # 同じ見出し語は、近さでは数えない
                best = np.maximum(ext[self.pad].max(axis=1), 0.0)
            if how != "違う語だけ":
                best = np.where([w[0] in s for s in self.lem], 1.0, best)
            out += g * best.astype(np.float32)
        return out / tot if tot > 0 else out


def rank_desc(sc):
    """点 → 順位（1 が一番上。同点は悪い方）。"""
    s = np.sort(np.asarray(sc))
    return (len(s) - np.searchsorted(s, sc, side="left")).astype(np.float32)


def fuse(a, b):
    return -(rank_desc(a) + rank_desc(b)) / 2.0


def fuse_abstain(a, b):
    """順位の平均。ただし、点が 0 の行（その読み方に手掛かりが 1 つも無い行）では、その読み方を数えない（run141 で先に決めた決まり。問いと棚だけで決まる）。
    両方に手掛かりの有る行 = 2 つの順位の平均。片方だけ = その順位。どちらも無い行 = 一番下（全部が同じ順位）。"""
    a, b = np.asarray(a, dtype=np.float32), np.asarray(b, dtype=np.float32)
    ra, rb = rank_desc(a), rank_desc(b)
    ha, hb = a != 0, b != 0
    out = np.full(len(a), float(len(a) + 1), dtype=np.float32)
    out[ha & hb] = (ra[ha & hb] + rb[ha & hb]) / 2.0
    out[ha & ~hb] = ra[ha & ~hb]
    out[~ha & hb] = rb[~ha & hb]
    return -out


PAIR_CLASSES = ("句どうし（採点しない）", "同じ見出し語", "問いの語に項目が無い", "相方が棚の語に無い", "相方が上に来る", "相方が上に来ない")


def pair_reach(pairs, vocab, shift=0, k=10, detail=False):
    """pairs: [dict(id, q=問いの側の語の並び, t=本文の側の語の並び)]。"""
    by_lem = {}
    for w, i in vocab.ix.items():
        by_lem.setdefault(w[0], []).append(i)
    recs = []
    for i, p in enumerate(pairs):
        t = pairs[(i + shift) % len(pairs)]
        qw = list(dict.fromkeys((x[0], x[1]) for x in p["q"]))
        tw = list(dict.fromkeys((x[0], x[1]) for x in t["t"]))
        rec = dict(id=p["id"], rank=None)
        if len(qw) != 1 or len(tw) != 1:
            rec["cls"] = PAIR_CLASSES[0]
        elif qw[0][0] == tw[0][0]:
            rec["cls"] = PAIR_CLASSES[1]
        else:
            sc = vocab.near(qw[0])
            cand = by_lem.get(tw[0][0], [])
            if sc is None:
                rec["cls"] = PAIR_CLASSES[2]
            elif not cand:
                rec["cls"] = PAIR_CLASSES[3]
            else:
                sc = sc.copy()
                if qw[0] in vocab.ix:
                    sc[vocab.ix[qw[0]]] = -2.0
                rec["rank"] = int(np.sum(sc >= max(sc[j] for j in cand)))
                rec["cls"] = PAIR_CLASSES[4] if rec["rank"] <= k else PAIR_CLASSES[5]
        recs.append(rec)
    if detail:
        return recs
    ranks = [r["rank"] for r in recs if r["rank"] is not None]
    return dict(ずらし=shift, k=k, 対の数=len(pairs), 棚の語の数=len(vocab.words), 分け={c: sum(r["cls"] == c for r in recs) for c in PAIR_CLASSES}, 採点した対=len(ranks),
                一位=sum(r == 1 for r in ranks), 百位以内=sum(r <= 100 for r in ranks), 順位の真ん中=float(np.median(ranks)) if ranks else None)
