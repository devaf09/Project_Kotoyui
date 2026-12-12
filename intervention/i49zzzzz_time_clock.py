"""時刻の刻みの波 v0.1（責任者 12/12「前後の区別は刻みの波の重なりを利用して、同じ仕組みを日の波として見てはどうか」、開発用）。

責任者の言う刻みの波: 素数を元にした周期の違う波をたくさん持ち、長い長さを一意にする。
  時刻 t の波 = 成分 j ごとに exp(2πi t / p_j)（p_j は素数の並び P を順に回す）。全部の組は P の積まで重ならない。
  2 つの時刻の近さ = 成分ごとの位相のずれの cos の平均。ずれ 0 で 1、隣の時刻は大きい素数の波が近いので高く、離れるほど下がる。
行と日: 行の刻み（素数 LINE_P）と日の刻み（別の素数 DAY_P）を掛けた物を、その時点の波にする。
報告: 物の波 × 場所の波 × 時点の波 を 1 つの記憶の波に足す（掛け算で結ぶ。物・場所の波は sha256 の位相。乱数は使わない）。
読む: 「物は時点 T でどこ」= 場所の候補ごとに、記憶の波と 物 × 場所 × 時点 T の重なり（実部 ÷ D）。T に近い時点の報告ほど強く鳴る。
  時点を今にすれば「今どこ」、前の時点にすれば「その時どこ」。古い報告は消さない（薄れの器と違い、強さを削らない）。
今できない事: 「T の時点で最後に報告された場所」ではなく「T に一番近い報告」を引く（T より後の報告も近ければ鳴る）。
  刻みは状況（地の文）の報告にだけ使う想定。セリフ（意見）の割れには使わない（後に言った方が勝ってしまう為）。入口・循環には未接続。
手で置いた値: D、素数の本数 N_P。v0.1 は行 40 本 = 2〜173、日は次の 40 本。v0.2（321 節）は最初の 80 本を交互に行・日へ分ける。
"""
from __future__ import annotations

import hashlib

import numpy as np

VERSION = "時刻の刻みの波 v0.4"
D, N_P = 2048, 40


def _primes(n, start=2):
    ps, k = [], start
    while len(ps) < n:
        if all(k % q for q in range(2, int(k ** 0.5) + 1)):
            ps.append(k)
        k += 1
    return ps


ALL_P = _primes(2 * N_P)
LINE_P, DAY_P = np.array(ALL_P[0::2], float), np.array(ALL_P[1::2], float)   # v0.2: 素数 80 本を交互に分ける（どちらにも小さい素数と大きい素数が入る）
V01_P = (np.array(ALL_P[:N_P], float), np.array(ALL_P[N_P:], float))         # v0.1 の分け方（日が大きい素数だけ。320 節で日を分けなかった）


def _per(ps, d=None):
    return ps[np.arange(d or D) % len(ps)]


def clock(t, ps, d=None):
    return np.exp(2j * np.pi * t / _per(ps, d))


def when(line, day=0):
    """時点の波 = 行の刻み × 日の刻み。"""
    return clock(line, LINE_P) * clock(day, DAY_P)


def sym(name, d=None):
    """記号の波（sha256 の流れから位相。乱数なし）。"""
    d = d or D
    out, k = b"", 0
    while len(out) < 2 * d:
        out += hashlib.sha256(f"{name}#{k}".encode()).digest()
        k += 1
    a = np.frombuffer(out[:2 * d], dtype=np.uint16).astype(float)
    return np.exp(2j * np.pi * a / 65536.0)


def near(t1, t2, ps=LINE_P):
    """2 つの時刻の近さ（成分の cos の平均）。"""
    return float(np.mean(np.cos(2 * np.pi * (t1 - t2) / _per(ps))))


class Memory:
    def __init__(self):
        self.wave, self.places = np.zeros(D, complex), []

    def put(self, item, place, line, day=0):
        self.wave += sym(item) * sym(place) * when(line, day)
        if place not in self.places:
            self.places.append(place)

    def read(self, item, line, day=0):
        """→ [(場所, 重なり)] 多い順。"""
        key = sym(item) * when(line, day)
        s = [(p, round(float(np.real(np.vdot(key * sym(p), self.wave))) / D, 4)) for p in self.places]
        return sorted(s, key=lambda x: -x[1])


NIGHT = 10   # v0.3: 日の変わり目に足す空きの行数（手で置いた値）
V01_LINE_P = V01_P[0]


def line_no(line, day, per_day):
    """v0.3: 日と行を 1 本の通し番号にする。日 1 の行 1 = 1。日ごとに per_day 行 + 夜の空き NIGHT。"""
    return (day - 1) * (per_day + NIGHT) + line


def rates(kind, d=None):
    """v0.4: 成分ごとの速さ（1 行で何周するか）。
    基本 = 素数 2〜173 の 40 本の 1 倍（v0.3）。速い = 素数 2〜47 の 15 本の 1 倍。
    倍音 = 40 本の素数 p ごとに、k / p（k = 1〜p−1 を sha256 で選ぶ）。混ぜ = 偶数の成分は基本、奇数の成分は倍音。"""
    d = d or D
    j = np.arange(d)
    base = 1.0 / _per(V01_LINE_P, d)
    if kind == "基本":
        return base
    if kind == "速い":
        return 1.0 / _per(np.array(ALL_P[:15], float), d)
    p = _per(V01_LINE_P, d)
    k = np.array([1 + int.from_bytes(hashlib.sha256(f"倍音#{i}".encode()).digest()[:4], "big") % (int(q) - 1) for i, q in zip(j, p)], float)
    harm = k / p
    if kind == "倍音":
        return harm
    if kind == "混ぜ":
        return np.where(j % 2 == 0, base, harm)
    raise ValueError(kind)


def near_r(dt, r):
    return float(np.mean(np.cos(2 * np.pi * dt * r)))


class Line:
    """v0.3: 行の刻み 1 本の記憶。d = 次元、seg = 何行ごとに波を新しく始めるか（None なら 1 本）。
    v0.4: kind = 成分の速さの組（rates）。既定 基本 は v0.3 と同じ。"""

    def __init__(self, d=None, seg=None, ps=None, kind="基本"):
        self.d, self.seg, self.ps = d or D, seg, V01_LINE_P if ps is None else ps
        self.r = None if kind == "基本" and ps is not None else rates(kind, self.d)
        self.waves, self.places = {}, []

    def _c(self, t):
        return clock(t, self.ps, self.d) if self.r is None else np.exp(2j * np.pi * t * self.r)

    def _k(self, t):
        return 0 if self.seg is None else (t - 1) // self.seg

    def put(self, item, place, t):
        w = self.waves.setdefault(self._k(t), np.zeros(self.d, complex))
        w += sym(item, self.d) * sym(place, self.d) * self._c(t)
        if place not in self.places:
            self.places.append(place)

    def read(self, item, t):
        w = self.waves.get(self._k(t), np.zeros(self.d, complex))
        key = sym(item, self.d) * self._c(t)
        s = [(p, round(float(np.real(np.vdot(key * sym(p, self.d), w))) / self.d, 4)) for p in self.places]
        return sorted(s, key=lambda x: -x[1])
