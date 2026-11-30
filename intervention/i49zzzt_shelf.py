"""I49zzzt: 取り外せる資料の記録を、波で持つ（持ち主の相談を研究担当がまとめた案 #39。未確定の試し）。まず作り物で、部品だけを確かめる段。

人格に関わる記憶（消さずに薄める）とは用途が違う、外の記録。一冊を足し引きで外せる事が要る。
ここに有る物（段 1）:
  pair_role / pair_perm  隣どうしの 2 語を結ぶ波。
      pair_role: 左の語に「左の席」の決まった位相を足してから掛ける。掛け算は入れ替えても同じなので、左右を入れ替えた組と同じ波になる（比べ役。使えない事を示す）。
      pair_perm: 左の語の波の次元を、決まった並べ替えで入れ替えてから掛ける。左右を入れ替えた組は別の波になる。
  unbind_right           結んだ波と左の語から、右の語を引く（1 語からの連想）。
  node_sum               節の波 = 子の語の波の和（属性を重ねる側。1 語でも反応する）。
  present_score          節の波に、ある語が入っているかの点。入っている語と入っていない語を分けられる割合（auc）を、足した数と次元ごとに数える。
  Shelf                  本ごとの和を別に持つ棚。足す・外す。外した後の誤差（作り直した棚との差）と、残りの本の語がまだ引けるか。
乱数は使わない。語の波は I49zzzs の waves（素数の平方根 × 黄金比 × 番号の 3 乗）。作り物の本は、黄金比の並びで語を選ぶ。
手で置いた物: 並べ替えの作り（番号 × STEP を次元で割った余り）、語の数、本・行の数、次元。
"""
from __future__ import annotations

import numpy as np

import i49zzzs_bind_state as M

PHI = M.PHI


def perm_index(dims):
    """決まった並べ替え（番号 × STEP を dims で割った余り。STEP は dims と互いに素な、dims × 黄金比に近い奇数）。"""
    step = int(dims * PHI) | 1
    while np.gcd(step, dims) != 1:
        step += 2
    return (np.arange(dims, dtype=np.int64) * step) % dims


def pair_role(left, right, role):
    return (role * left * right).astype(np.complex64)


def pair_perm(left, right, idx):
    return (left[idx] * right).astype(np.complex64)


def unbind_right(pair, left, idx):
    return (pair * np.conj(left[idx])).astype(np.complex64)


def node_sum(words):
    return np.asarray(words).sum(0).astype(np.complex64)


def order_check(dims=1024, n=16):
    """左右を入れ替えた組が別の波になるか。→ 作りごとの、波の差 ÷ 波の大きさ の平均と、1 語から相手を引いた当たり。"""
    w = M.waves(2 * n + 1, dims)
    role, idx = w[-1], perm_index(dims)
    out = {}
    for name, fn in (("左の席の位相", lambda a, b: pair_role(a, b, role)), ("決まった並べ替え", lambda a, b: pair_perm(a, b, idx))):
        d = [float(np.linalg.norm(fn(w[2 * i], w[2 * i + 1]) - fn(w[2 * i + 1], w[2 * i])) / np.sqrt(dims)) for i in range(n)]
        out[name] = round(float(np.mean(d)), 4)
    mem = sum(pair_perm(w[2 * i], w[2 * i + 1], idx) for i in range(n))
    hit = rev = 0
    for i in range(n):
        sc = np.real(w[:2 * n].conj() @ unbind_right(mem, w[2 * i], idx)) / dims
        hit += int(np.argmax(sc)) == 2 * i + 1
        sc2 = np.real(w[:2 * n].conj() @ unbind_right(mem, w[2 * i + 1], idx)) / dims      # 右の語を左として聞く（順が逆の問い）
        rev += int(np.argmax(sc2)) == 2 * i
    out["左の語から右の語を引く"] = round(hit / n, 4)
    out["順が逆の問いで相手が出る"] = round(rev / n, 4)
    out["組の数"], out["次元"] = n, dims
    return out


def present_score(n_items, dims, vocab=None):
    """節の波に n_items 個の語を足した時、入っている語（1 回ずつ）と入っていない語を、点で分けられる割合。"""
    vocab = vocab or 2 * n_items
    w = M.waves(vocab, dims)
    inside = [int((i * PHI * vocab) % vocab) for i in range(1, vocab + 1)]
    seen, picked = set(), []
    for x in inside:
        if x not in seen:
            seen.add(x)
            picked.append(x)
        if len(picked) == n_items:
            break
    node = node_sum(w[picked])
    sc = np.real(w.conj() @ node) / dims
    a = sc[picked][:, None]
    b = np.delete(sc, picked)[None, :]
    return dict(足した数=len(picked), 次元=dims, 分けられる割合=round(float(np.mean((a > b) + 0.5 * (a == b))), 4), 見込みの雑音=round(float(np.sqrt(len(picked) / dims)), 4),
                入っている語の点の平均=round(float(sc[picked].mean()), 4), 入っていない語の点の散らばり=round(float(np.delete(sc, picked).std()), 4))


class Shelf:
    """本ごとの和を別に持つ棚。棚の波は足し引きで保つ。"""

    def __init__(self, dims):
        self.dims, self.books, self.total = dims, {}, np.zeros(dims, dtype=np.complex64)

    def add(self, name, wave):
        self.books[name] = wave.astype(np.complex64)
        self.total = (self.total + self.books[name]).astype(np.complex64)

    def remove(self, name):
        self.total = (self.total - self.books.pop(name)).astype(np.complex64)

    def rebuilt(self):
        return np.sum(list(self.books.values()), axis=0).astype(np.complex64) if self.books else np.zeros(self.dims, dtype=np.complex64)

    def drift(self):
        """足し引きで保った棚と、残った本から作り直した棚の差 ÷ 作り直した棚の大きさ。"""
        r = self.rebuilt()
        return float(np.linalg.norm(self.total - r) / max(float(np.linalg.norm(r)), 1e-9))


def shelf_check(dims=4096, n_books=8, words_per_book=64, cycles=50):
    """本を足して、1 冊を外す。外した本の語と残った本の語の点、外して戻すを繰り返した後の誤差。"""
    w = M.waves(n_books * words_per_book, dims)
    sh = Shelf(dims)
    for b in range(n_books):
        sh.add(b, node_sum(w[b * words_per_book:(b + 1) * words_per_book]))
    score = lambda wave: np.real(w.conj() @ wave) / dims
    before = score(sh.total)
    gone = sh.books[0].copy()
    sh.remove(0)
    after = score(sh.total)
    own, rest = slice(0, words_per_book), slice(words_per_book, None)
    out = dict(次元=dims, 本の数=n_books, 一冊の語の数=words_per_book,
               外す前_外す本の語の点=round(float(before[own].mean()), 4), 外した後_外した本の語の点=round(float(after[own].mean()), 4),
               外す前_残る本の語の点=round(float(before[rest].mean()), 4), 外した後_残る本の語の点=round(float(after[rest].mean()), 4), 外した直後の誤差=sh.drift())
    for _ in range(cycles):
        sh.add(0, gone)
        sh.remove(0)
    out[f"足して外すを {cycles} 回の後の誤差"] = sh.drift()
    return out
