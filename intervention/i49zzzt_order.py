"""I49zzzt 段 4: 語の順を区別する結び方 (b) を、本物の本の行で確かめる。

問い: 同じ 2 語が両方の順で出る行（A が先の行と、B が先の行）が棚に有る時、「A が先」の問いで、A が先の行を B が先の行より上に出せるか。
行の持ち方は 3 つ（比べるため）:
  "属性だけ"        行の鍵（文字 2 つ組の波の和の位相。段 2 の平らな波と同じ）。順の情報は持たない（比べ役。半々に成るはず）。
  "隣の組"          行の中で隣り合った語（words_of の並びで続いた 2 つ）を、左の語を決まった並べ替えで入れ替えてから掛けて、足す（段 1 の pair_perm）。
  "行の中の全部の組"  行の中の、前後の順の付いた全部の 2 語を同じ様に結んで足す（離れた語の順も持つ。入れる数は語の数の 2 乗で増える）。
語の波は、その語の文字 2 つ組の波の和の位相（text_key）。乱数は使わない。
ここに有る物:
  order_queries(rows, adjacent)  → [dict(問い=(A, B), 正解=A が先だけの行, 罠=B が先だけの行)]（両方の向きを 1 問ずつ）。
  OrderIndex(rows, dims, kind)   scores((A, B)) → 行ごとの点。
  order_eval(index, queries)     正解の行と罠の行の、点の勝ち負け（同点は半分）、棚の全部の行の中での 1 位（正解 / 罠 / 他）。
手で置いた物: 持ち方 3 つ、語の切り方（段 2 と同じ）、次元。
"""
from __future__ import annotations

import numpy as np

import i49zzzs_bind_state as M
import i49zzzt_books as B
import i49zzzt_shelf as S

KINDS = ("属性だけ", "隣の組", "行の中の全部の組")


def order_queries(rows, adjacent=True):
    out = []
    op = B.order_pairs(rows, adjacent)
    for (a, b) in sorted(op):
        fa, fb = op[(a, b)]
        ta, tb = fa - fb, fb - fa
        if ta and tb:
            out.append(dict(問い=(a, b), 正解=ta, 罠=tb))
            out.append(dict(問い=(b, a), 正解=tb, 罠=ta))
    return out


class OrderIndex:
    def __init__(self, rows, dims=1024, kind="隣の組"):
        assert kind in KINDS
        self.kind, self.dims, self.name = kind, dims, f"{kind}・{dims} 次元"
        self.idx = S.perm_index(dims)
        self._w = {}
        self.items = 0
        if kind == "属性だけ":
            self.flat = B.FlatWaves(rows, dims)
            self.items = len(rows)
            return
        self.k = np.zeros((len(rows), dims), dtype=np.complex64)
        for i, r in enumerate(rows):
            ws = B.words_of(r[3])
            pairs = list(zip(ws, ws[1:])) if kind == "隣の組" else [(ws[a], ws[b]) for a in range(len(ws)) for b in range(a + 1, len(ws))]
            for a, b in pairs:
                if a != b:
                    self.k[i] += S.pair_perm(self.word(a), self.word(b), self.idx)
                    self.items += 1

    def word(self, w):
        if w not in self._w:
            self._w[w] = M.text_key(w, self.dims)
        return self._w[w]

    def scores(self, query):
        if self.kind == "属性だけ":
            return self.flat.scores(list(query))
        q = S.pair_perm(self.word(query[0]), self.word(query[1]), self.idx)
        return (np.real(self.k @ np.conj(q)) / self.dims).astype(np.float32)

    def scores_text(self, text):
        """問いの文から。行と同じ作りで、文の語（words_of）の組を結んで足した物との近さ。語が 2 つ未満なら全部 0。"""
        if self.kind == "属性だけ":
            return self.flat.scores([text])
        ws = B.words_of(text)
        pairs = list(zip(ws, ws[1:])) if self.kind == "隣の組" else [(ws[a], ws[b]) for a in range(len(ws)) for b in range(a + 1, len(ws))]
        q = np.zeros(self.dims, dtype=np.complex64)
        for a, b in pairs:
            if a != b:
                q += S.pair_perm(self.word(a), self.word(b), self.idx)
        return (np.real(self.k @ np.conj(q)) / self.dims).astype(np.float32)


def order_eval(index, queries, detail=False):
    """detail=True なら、問いごとの「正解が罠より上の割合」の並びを返す（例を出すため）。"""
    win = n = 0.0
    top = dict(正解=0, 罠=0, 他=0)
    per = []
    for q in queries:
        sc = index.scores(q["問い"])
        t = np.asarray([sc[i] for i in sorted(q["正解"])])[:, None]
        d = np.asarray([sc[i] for i in sorted(q["罠"])])[None, :]
        w = float(np.sum((t > d) + 0.5 * (t == d)))
        per.append(round(w / (t.size * d.size), 3))
        win += w
        n += t.size * d.size
        b = int(np.argmax(sc))
        top["正解" if b in q["正解"] else "罠" if b in q["罠"] else "他"] += 1
    if detail:
        return per
    m = max(len(queries), 1)
    return dict(持ち方=index.name, 問い=len(queries), 正解が罠より上の割合=round(win / max(n, 1), 4), 一位が正解=round(top["正解"] / m, 4), 一位が罠=round(top["罠"] / m, 4),
                一位が他の行=round(top["他"] / m, 4), 結んだ組の数=index.items)
