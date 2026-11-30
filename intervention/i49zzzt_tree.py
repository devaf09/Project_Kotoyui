"""I49zzzt 段 3: 行 → 章 → 本 の木で引く。上の段の節で当たりを付けて降りる道と、葉（行）を直に引く道を比べる。

節の持ち方は 3 つ（比べるため。どれも乱数は使わない）:
  "行の鍵の和"       章の節 = その章の行の鍵（大きさ 1 の波）の和。行 1 つが同じ重さ。
  "2 つ組の波の和"   章の節 = その章の全部の文字 2 つ組の波の和（案 (a) の「属性を重ねる」に当たる。組 1 つが同じ重さ）。
  "数え"             章の節 = その章の文字 2 つ組の数え（波を使わない比べ役。節の大きさが決まっていない）。
本の節は、章の節の和。問いとの近さは cos（節の大きさで割る）。
ここに有る物:
  Tree(rows, kind, dims)   木を作る。node_scores(問い) → (本ごとの点, 章ごとの点)。
  route(tree, rows, queries, shift)   道案内だけの数: 正解の行を持つ本・章が、上から何番目に来るか。shift で問いと正解をずらすと、当てずっぽうの時の数に成る（確かめ用）。
  block_rows / block_size   章の代わりに、決まった数の行ごとの束を節にする（節 1 つに入れる数を、次元の 4 分の 1 ほどまでに抑える）。
  Descent(tree, beam_books, beam_chapters)   降りて引く検索（evaluate にそのまま渡せる）。見なかった行は点 -2。比べた節と行の数も数える。
手で置いた物: 節の持ち方 3 つ、近さを cos にした事、降りる幅（beam）、次元、束の大きさの決め方（次元の 4 分の 1。段 1 の数から）。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzs_bind_state as M
import i49zzzt_books as B

KINDS = ("行の鍵の和", "2 つ組の波の和", "数え")


def gram_sum(text, dims):
    """文の、文字 2 つ組の波の和（大きさを揃えない）。"""
    t = "".join(text.split())
    acc = np.zeros(dims, dtype=np.complex64)
    for i in range(len(t) - 1):
        acc += M.gram_wave(t[i:i + 2], dims)
    return acc


def layout(rows):
    """→ 本の名前の並び, 章（本の番号, 章の番号）の並び, 行ごとの章の位置, 章ごとの本の位置。"""
    books, chaps, row_chap = [], [], []
    for b, c, _, _ in rows:
        if not books or books[-1] != b:
            books.append(b)
        key = (len(books) - 1, c)
        if not chaps or chaps[-1] != key:
            chaps.append(key)
        row_chap.append(len(chaps) - 1)
    return books, chaps, np.asarray(row_chap), np.asarray([k[0] for k in chaps])


def block_rows(rows, block):
    """章の代わりに、本の中で続いた block 行ごとの束を「章」として持つ行の並びを返す（本文と行の番号はそのまま）。"""
    return [(b, k // block, k, ln) for b, _, k, ln in rows]


def block_size(rows, dims, share=0.25):
    """束 1 つの行の数 = 次元 × share ÷ 行 1 つの文字 2 つ組の数の平均（段 1 で見た「次元の 4 分の 1 ほどまで」を当てる。1 以上）。"""
    per = float(np.mean([max(len("".join(r[3].split())) - 1, 1) for r in rows]))
    return max(int(dims * share / per), 1)


class Tree:
    def __init__(self, rows, kind, dims=1024, wave_leaf=False):
        """wave_leaf: 節が「数え」の時に、葉（行）だけを波で持つ（節 = 数え・葉 = 波 の形）。"""
        assert kind in KINDS
        self.kind, self.dims = kind, dims
        self.books, self.chaps, self.row_chap, self.chap_book = layout(rows)
        nc, nb = len(self.chaps), len(self.books)
        if kind == "数え":
            self.name = "木・数え" + ("（葉は波）" if wave_leaf else "")
            flat = B.FlatCounts(rows)
            self.leaf = B.FlatWaves(rows, dims) if wave_leaf else flat
            self.c = [Counter() for _ in range(nc)]
            for g, ci in zip(flat.g, self.row_chap):
                self.c[ci].update(g)
            self.b = [Counter() for _ in range(nb)]
            for cc, bi in zip(self.c, self.chap_book):
                self.b[bi].update(cc)
            self.cn = [float(np.sqrt(sum(v * v for v in x.values()))) or 1.0 for x in self.c]
            self.bn = [float(np.sqrt(sum(v * v for v in x.values()))) or 1.0 for x in self.b]
        else:
            self.name = f"木・{kind}"
            self.leaf = B.FlatWaves(rows, dims)
            src = self.leaf.k if kind == "行の鍵の和" else np.asarray([gram_sum(r[3], dims) for r in rows], dtype=np.complex64)
            self.c = np.zeros((nc, dims), dtype=np.complex64)
            np.add.at(self.c, self.row_chap, src)
            self.b = np.zeros((nb, dims), dtype=np.complex64)
            np.add.at(self.b, self.chap_book, self.c)
            self.cn = np.linalg.norm(self.c, axis=1) + 1e-9
            self.bn = np.linalg.norm(self.b, axis=1) + 1e-9

    def node_scores(self, query):
        if self.kind == "数え":
            q = sum((B.grams(w) for w in query), Counter())
            f = lambda nodes, norms: np.asarray([sum(v * x.get(k, 0) for k, v in q.items()) / n for x, n in zip(nodes, norms)], dtype=np.float32)
            return f(self.b, self.bn), f(self.c, self.cn)
        qk = self.leaf.key(query)
        return (np.real(self.b.conj() @ qk) / self.bn).astype(np.float32), (np.real(self.c.conj() @ qk) / self.cn).astype(np.float32)

    def node_storage(self):
        if self.kind == "数え":
            return dict(単位="組と数の対", 数=sum(len(x) for x in self.c) + sum(len(x) for x in self.b))
        return dict(単位="複素数（complex64）", 数=int(self.c.size + self.b.size))


def _rank(scores, good):
    """good（番号の集合）の中で一番上の物の順位（同点は悪い方に数える）。"""
    best = max(scores[i] for i in good)
    return int(np.sum(scores >= best)) - int(sum(scores[i] == best for i in good)) + 1


def route(tree, rows, queries, shift=0, detail=False):
    """道案内だけ: 正解の行を持つ本・章の順位。shift ≠ 0 なら、問い i の点で 問い i+shift の正解を見る（当てずっぽうの時の数）。"""
    recs = []
    for i, q in enumerate(queries):
        t = queries[(i + shift) % len(queries)]
        sb, sc = tree.node_scores(q["問い"])
        good_c = {int(tree.row_chap[r]) for r in t["正解"]}
        good_b = {int(tree.chap_book[c]) for c in good_c}
        recs.append(dict(band=t["帯"], n=q["語の数"], book=_rank(sb, good_b), chap=_rank(sc, good_c)))
    if detail:
        return recs

    def summ(rs):
        if not rs:
            return dict(問い=0)
        f = lambda key, k: round(sum(r[key] <= k for r in rs) / len(rs), 4)
        return dict(問い=len(rs), 本が一位=f("book", 1), 本が二位以内=f("book", 2), 章が一位=f("chap", 1), 章が四位以内=f("chap", 4), 章が八位以内=f("chap", 8))

    out = dict(節=tree.name, ずらし=shift, 本の数=len(tree.books), 章の数=len(tree.chaps), 全体=summ(recs))
    out["帯ごと"] = {nm: summ([r for r in recs if r["band"] == nm]) for nm, _, _ in B.BANDS}
    out["語の数ごと"] = {f"{k} 語": summ([r for r in recs if r["n"] == k]) for k in (1, 2)}
    return out


class Descent:
    """降りて引く: 点の高い本 beam_books 冊 → その中の点の高い章 beam_chapters 個 → その章の行だけを葉の検索で比べる。"""

    def __init__(self, tree, beam_books, beam_chapters):
        self.tree, self.bb, self.bc = tree, beam_books, beam_chapters
        self.name = f"{tree.name}・本 {beam_books}・章 {beam_chapters}"
        self.compared, self.asked = 0, 0

    def scores(self, query):
        t = self.tree
        sb, sc = t.node_scores(query)
        keep_b = set(np.argsort(-sb, kind="stable")[:self.bb].tolist())
        cand = [c for c in np.argsort(-sc, kind="stable").tolist() if int(t.chap_book[c]) in keep_b][:self.bc]
        mask = np.isin(t.row_chap, cand)
        out = np.full(len(t.row_chap), -2.0, dtype=np.float32)
        out[mask] = t.leaf.scores(query)[mask]        # 測るのは当たりと数。葉は全部計算してから隠している（時間は比べない）
        self.compared += len(sb) + int(np.isin(t.chap_book, list(keep_b)).sum()) + int(mask.sum())
        self.asked += 1
        return out

    def storage(self):
        return dict(節=self.tree.node_storage(), 葉=self.tree.leaf.storage(), 一問あたりの比べた数=round(self.compared / max(self.asked, 1), 1))
