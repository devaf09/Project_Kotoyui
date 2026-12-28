"""話者ごとの証拠の記録（部品の候補。番号は未定）。

話者の名を問いにして、「支持」と「反証」を別々の記号で、足す方式（W01）の波に積む。差し引きは波の外で行う。
時点の刻み（L02）と、出来事の記号は、問いに成分ごとの積で足せる（どちらも任意）。

波の記憶そのものは kotoyui_wavememory（候補）、刻みは kotoyui_clock（L02）を、そのまま使う。ここには、問いの作り方と、読みの並べ方だけを書く。
元: kotoyui_results/order75〜order78（掲示 #3043、#3047、#3051、#3055）。
"""
import numpy as np
import kotoyui_wavememory as W
import kotoyui_clock as C


class Evidence:
    def __init__(self, init, support, contra, primes=None):
        """init: 初期波。support、contra: 「支持」「反証」の記号（外から渡す）。primes: 刻みの素数の並び（既定は 2〜47 の 15 本）。"""
        self.d = len(init)
        self.mem = W.Memory("W01", [np.asarray(init, dtype=np.complex128)])
        self.kinds = {"支持": np.asarray(support, dtype=np.complex128), "反証": np.asarray(contra, dtype=np.complex128)}
        self.cands = np.stack([self.kinds["支持"], self.kinds["反証"]])
        self.ps = list(primes) if primes is not None else C.primes(15)

    def key(self, speaker, t=None, event=None):
        """問い = 話者 [× 時点の刻み] [× 出来事]。刻みは作ったまま使い、伸び縮みも増幅もしない。"""
        k = np.asarray(speaker, dtype=np.complex128)
        if t is not None:
            k = k * C.clock(t, self.ps, self.d).astype(np.complex128)
        if event is not None:
            k = k * np.asarray(event, dtype=np.complex128)
        return k

    def add(self, speaker, kind, t=None, event=None):
        """kind は「支持」か「反証」。1 回の書き込みで、その得点が 1.0 前後上がる。消す操作は無い。"""
        self.mem.write(self.key(speaker, t, event), self.kinds[kind])

    def read(self, speaker, t=None, event=None):
        """書いた時と同じ形の問いで読む。返り値は 支持、反証、正味（支持 − 反証。波の外の引き算）。"""
        s, c = (float(x) for x in self.mem.read(self.key(speaker, t, event), self.cands))
        return dict(支持=s, 反証=c, 正味=s - c)

    def near(self, t1, t2):
        """2 つの時点の刻みの近さ。別の時点の証拠は、この分だけ（負の時は負の向きに）混ざる。"""
        return C.clock_near(t1, t2, self.ps, self.d)
