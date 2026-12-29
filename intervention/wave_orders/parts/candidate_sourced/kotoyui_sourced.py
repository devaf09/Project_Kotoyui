"""発信元つきの報告の記憶（測りの手順の候補。番号は未定。本流には繋いでいない）。

問い = 名 × 発信元 [× 時点の刻み] に、長期の「今の首位を引いてから足す」書き方（kotoyui_relearn の write_relearn、重み 1）で書く。
読みは、渡された発信元（と時点）の問いで 1 つずつ読み、得点を波の外でそのまま足す（重みは掛けない）。
同じ発信元の同じ報告は飽和して 1 回分に成り、別々の発信元は数として残る。同じ発信元の言い直しは、前の報告を消す。
発信元の一覧、時点の一覧は、外から渡す。どちらが正しいかは、見ていない。
元: kotoyui_results/order87、order88、order90（掲示 #3140、#3183、#3199）。
"""
import numpy as np
import kotoyui_relearn as R
import kotoyui_clock as C


class SourcedMemory:
    def __init__(self, init, cands, primes=None):
        self.long = R.LongMemory(init, cands); self.d = len(init)
        self.ps = list(primes) if primes is not None else C.primes(15)

    def key(self, name, source, t=None):
        k = np.asarray(name, np.complex128) * np.asarray(source, np.complex128)
        return k if t is None else k * C.clock(t, self.ps, self.d).astype(np.complex128)

    def report(self, name, source, value, t=None):
        """発信元 source が、name について value と言った、を書く。返り値は（引いた候補の番号、その得点）。"""
        return self.long.write_relearn(self.key(name, source, t), value)

    def read_one(self, name, source, t=None):
        return self.long.read(self.key(name, source, t))

    def read(self, name, sources, ts=None):
        """sources（と、在れば同じ長さの ts）の問いで読んで足した得点の並び。和は波の外の足し算。"""
        ts = ts if ts is not None else [None] * len(sources)
        return sum(self.read_one(name, s, t) for s, t in zip(sources, ts))
