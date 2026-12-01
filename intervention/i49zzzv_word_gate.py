"""I49zzzv: 意味の入口を、手元の語板の属性で小さく確かめる（語だけ。研究担当の組み方 = 掲示板 #52。未確定の試し）。

run125 で、問いと正解の行で文字が重ならない問いは、文字を使う検索では引けなかった。語板の属性（I49m の AttrBase）が入口に成るかを、行の検索に入れる前に、語だけで数える。
ここに有る物:
  coverage(lines, attr)      棚の行の内容語（見出し語）の内、語板に項目が有る割合（種類と延べ。品詞ごと）。
  Vocab(lines, attr)         棚に出た、項目の有る語の表（属性の向き。大きさ 1）。near(語) → 語ごとの近さ。swap=True なら、属性の行き先を語どうしで入れ替えた表（比べ役。黄金比の歩みで決めた並べ替え）。
  reach(queries, lines, vocab, shift)   問いにだけ有る内容語（正解の行に同じ見出し語が無い語）ごとに、正解の行にだけ有る語の内で一番上の物が、棚の語の中で何番目に来るか。
                             語ごとに 4 つに分ける: 項目が無い / 相方の候補が板に無い / 相方が k 位以内 / それより下。shift ≠ 0 なら、問い i の語で 問い i+shift の正解の行を見る（当てずっぽうの時の数）。
語の持ち方: (見出し語, UPOS)。lines は {行の番号: 語の並び}、queries は [dict(id, row, toks)]。
「相方」は人が付けた対ではない（問いの語と、正解の行の語の、どれかが近いかを見るだけ）。なので、ずらした時の数と必ず並べて読む。
乱数は使わない。手で置いた物: 使う品詞（I49zzzl と同じ）、近さを cos にした事、k = 10。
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
