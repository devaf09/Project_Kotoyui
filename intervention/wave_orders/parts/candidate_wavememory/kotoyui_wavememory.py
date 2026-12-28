"""波の記憶の 5 方式、束への分け、区切りからの書き直し（部品の候補。番号は未定）。

依存: numpy だけ。乱数は使いません。記号は外から渡します（L01 の sym など、大きさ 1 の複素の並び）。
元: kotoyui_results/order66〜order74（2026-12-28 の M1〜M4b と訂正・破損の確かめ）。式は
research_plan_wave_operations_v1 の W01／W09／W19／W27／W31。
"""
import numpy as np

_F = lambda x: np.fft.fft(x, norm="ortho")
_Fi = lambda x: np.fft.ifft(x, norm="ortho")


def phase_filter(k):
    """k のフーリエ変換を、成分ごとの大きさで割った、位相だけの並び（厳密な 0 は 1）。"""
    f = _F(k); a = np.abs(f); z = a == 0
    return np.where(z, 1.0, f / np.where(z, 1.0, a))


BIND = {"mul": lambda k, v: k * v, "conv": lambda k, v: _Fi(phase_filter(k) * _F(v))}
UNBIND = {"mul": lambda r, k: r * np.conj(k), "conv": lambda r, k: _Fi(np.conj(phase_filter(k)) * _F(r))}
RECORD = {"add": lambda Y, T: Y + T, "phase": lambda Y, T: Y * np.exp(1j * np.imag(T * np.conj(Y)))}
READ = {"diff": lambda Y, H: Y - H, "tangent": lambda Y, H: 1j * H * np.imag(Y * np.conj(H))}
WAYS = {"W01": ("mul", "add", "diff"), "W09": ("mul", "phase", "diff"), "W19": ("conv", "add", "diff"),
        "W27": ("conv", "phase", "diff"), "W31": ("conv", "phase", "tangent")}


def scores(x, cands):
    """符号付きの得点（複素の内積の実部 ÷ 成分の数）。cands は（語の数 × 成分）の並び。"""
    return np.real(np.conj(cands) @ x) / x.shape[0]


class Memory:
    """1 つ以上の束に分けた、波の記憶。初期波は読み取り専用で、読み出しは状態を変えません。

    way: "W01" などの名前。inits: 束ごとの初期波の一覧（長さが束の数）。
    束を分ける時は、記号も「束の成分の数」で作って渡します。
    """

    def __init__(self, way, inits):
        self.bind_kind, self.rec_kind, self.read_kind = WAYS[way]
        self.H = [np.asarray(h, np.complex128) for h in inits]
        for h in self.H: h.setflags(write=False)
        self.Y = [h.copy() for h in self.H]
        self.count = 0                      # 書いた回数（順番の割り当てに使う）

    @property
    def bundles(self): return len(self.H)

    def write(self, key, value, bundle=None):
        """（key, value）を 1 組書く。bundle を渡さなければ、順番に回す。書いた束の番号を返す。"""
        b = self.count % self.bundles if bundle is None else bundle
        self.Y[b] = RECORD[self.rec_kind](self.Y[b], BIND[self.bind_kind](key, value))
        self.count += 1
        return b

    def read(self, key, cands, bundle=None):
        """key から読んだ、候補ごとの得点。bundle を渡せばその束だけ（指定の読み。補助の情報が要る）、
        渡さなければ全部の束を読んで、候補ごとの最大（全束の読み）。全部が同点なら、首位は意味を持ちません。"""
        bs = range(self.bundles) if bundle is None else [bundle]
        sc = np.stack([scores(UNBIND[self.bind_kind](READ[self.read_kind](self.Y[b], self.H[b]), key), cands) for b in bs])
        return sc.max(axis=0)

    def state(self): return [y.copy() for y in self.Y]

    def restore(self, state, count): self.Y = [np.array(y, np.complex128) for y in state]; self.count = count


class ReplayLog:
    """区切りごとの状態と、書いた組の番号の列から、どの時点の状態も書き直して戻す。

    番号の対（名の番号, 物の番号, 束の番号）は、記号を引ける一覧 symbols と一緒に使います。
    同じ記号、同じ式、同じ順なら、戻した状態は、元と 1 ビットも違いません（倍精度のまま保存した時）。
    """

    def __init__(self, mem, every=8):
        self.mem, self.every = mem, every
        self.saved = {0: mem.state()}; self.ids = []

    def write(self, key_id, value_id, symbols, bundle=None):
        b = self.mem.write(symbols[key_id], symbols[value_id], bundle)
        self.ids.append((key_id, value_id, b))
        if len(self.ids) % self.every == 0: self.saved[len(self.ids)] = self.mem.state()
        return b

    def rebuild(self, t, symbols):
        """時点 t（t 組を書いた後）の状態を持つ、新しい Memory を返す。書き直しは、最大 every − 1 回。"""
        base = max(s for s in self.saved if s <= t)
        m = Memory.__new__(Memory); m.bind_kind, m.rec_kind, m.read_kind = self.mem.bind_kind, self.mem.rec_kind, self.mem.read_kind
        m.H = self.mem.H; m.Y = [y.copy() for y in self.saved[base]]; m.count = base
        for k, v, b in self.ids[base:t]: m.write(symbols[k], symbols[v], b)
        return m
