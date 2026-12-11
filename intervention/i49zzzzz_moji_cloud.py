"""文字の雲 v0.1（責任者 12/12 の案「文字の式で、数で関連性を学ぶ雲を試す」。開発用の小さな計算。入口・循環・語板には未接続）。

題材: かな数文字 + 記号 + かな数文字 の式。記号 PLUS = 左右をそのままつなぐ。記号 MINUS = 左右に共通の文字を両方から抜いてつなぐ（規則は rule）。
波: 文字 1 つ = 長さ D の位相の並び（名前から sha256 で決まる。乱数は使わない）。位置 = 並びを SHIFT ずつ巡回でずらす。重ね = 足す。結び = 要素ごとに掛ける。
雲は 2 種類:
  丸ごとの雲（whole_*）: 問いの波（式の全部を位置ごとにずらして足す）→ 答えの波（答えの文字 + 終わりの印）への 1 枚の変換。
     learn_sum = 例ごとの「答え × 問い」を足すだけ。learn_fit = 全部の例にできるだけ合うように整える（係数 LAM だけ手で置く）。
     読み出し = 位置ごとにずらしを戻し、全部の文字と比べて一番近い文字。終わりの印が一番近くなったら止める。
  手繰る雲（step_*）: 式を左から 1 文字ずつ見る。見せる物 = 今の文字の波 + 響き（今の文字の波と、式のほかの場所の波の重なり）。位置の番号は見せない。
     雲が答える物 = 写す / 飛ばす / 終わる の 1 つ。学ぶのは「どの記号のどの場面でどれを選ぶか」だけ（1 文字ずつ見る事・響きを測る事・3 つの動作は与えた物）。
記号の入れ方（bind）: False = 記号を 1 つの成分として足す。True = 記号を全体に掛けて結ぶ。
分かっている弱さ: 丸ごとの雲は位置を絶対の番号で覚える（長さが変わると止まれない、左右を比べられない）。手繰る雲の響きは式全体で測る（同じ側に同じ文字が 2 回ある MINUS の式は誤るはず。未測定）。
手で置いた値: D、SHIFT、LAM、文字の表（濁音・半濁音を含むかな 71 字）、3 つの動作。しきい値は無い。
"""
from __future__ import annotations

import hashlib

import numpy as np

VERSION = "文字の雲 v0.1"
D, SHIFT, LAM = 2048, 37, 1e-3
KANA = list("あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ")
PLUS, MINUS, END, RING = "＋", "ー", "終", "響き"
OPS = (PLUS, MINUS)
COPY, SKIP, STOP = "写す", "飛ばす", "終わる"
ACTS = (COPY, SKIP, STOP)


def stream(tag):
    """名前から決まる 16 ビットの数の列（乱数の代わり）。"""
    i = 0
    while True:
        h = hashlib.sha256(f"{tag}/{i}".encode()).digest()
        i += 1
        for j in range(0, 32, 2):
            yield int.from_bytes(h[j:j + 2], "big")


class Waves:
    """文字・記号・印の波の表。dim = 波の長さ。"""

    def __init__(self, dim=D, shift=SHIFT):
        self.dim, self.shift, self._v = dim, shift, {}
        self.names = KANA + [END]
        self.table = np.stack([self[c] for c in self.names])
        self.acts = np.stack([self[a] for a in ACTS])

    def __getitem__(self, w):
        if w not in self._v:
            g = stream("位相/" + w)
            self._v[w] = np.exp(2j * np.pi * np.array([next(g) for _ in range(self.dim)]) / 65536)
        return self._v[w]

    def seq(self, toks):
        """並び → 位置ごとにずらして足した波。"""
        return sum(np.roll(self[c], k * self.shift) for k, c in enumerate(toks))

    def read(self, x, maxlen=12):
        """波 → 文字の並び（終わりの印まで）。"""
        out = []
        for j in range(maxlen):
            c = self.names[int(np.argmax((self.table.conj() @ np.roll(x, -j * self.shift)).real))]
            if c == END:
                break
            out.append(c)
        return "".join(out)


def rule(left, op, right):
    """式の正しい答え。"""
    if op == PLUS:
        return left + right
    both = set(left) & set(right)
    return "".join(c for c in left if c not in both) + "".join(c for c in right if c not in both)


def gen(tag, op, n, nl=4, nr=4, shared=1, avoid=()):
    """式を n 個、決まった列から作る。→ [(左, 記号, 右)]。MINUS は共通の文字がちょうど shared 個で、ほかは全部違う。avoid の式は作らない。"""
    g, out, seen = stream(tag), [], set(avoid)
    while len(out) < n:
        if op == PLUS:
            left = "".join(KANA[next(g) % len(KANA)] for _ in range(nl))
            right = "".join(KANA[next(g) % len(KANA)] for _ in range(nr))
        else:
            cs = []
            while len(cs) < nl + nr - shared:
                c = KANA[next(g) % len(KANA)]
                if c not in cs:
                    cs.append(c)
            L, R = cs[shared:nl], cs[nl:]
            for sh in cs[:shared]:
                pl, pr = next(g) % (len(L) + 1), next(g) % (len(R) + 1)
                L, R = L[:pl] + [sh] + L[pl:], R[:pr] + [sh] + R[pr:]
            left, right = "".join(L), "".join(R)
        if (left, op, right) in seen:
            continue
        seen.add((left, op, right))
        out.append((left, op, right))
    return out


def _fit(X, Y, lam=LAM):
    """列 = 例。Y ≈ M X に成る M（例の数が波の長さより多い時は波の側、少ない時は例の側で解く。答えは同じ）。"""
    n = X.shape[1]
    if n <= X.shape[0]:
        G = X.conj().T @ X
        return Y @ np.linalg.solve(G + lam * np.trace(G).real / n * np.eye(n), X.conj().T)
    G = X @ X.conj().T
    return Y @ X.conj().T @ np.linalg.inv(G + lam * np.trace(G).real / X.shape[0] * np.eye(X.shape[0]))


# ---- 丸ごとの雲 ----

def whole_question(w, left, op, right, bind):
    if bind:
        return w[op] * w.seq(list(left) + [END] + list(right))
    return w.seq(list(left) + [op] + list(right))


def whole_answer(w, text):
    return w.seq(list(text) + [END])


def _whole_xy(w, exs, bind):
    return (np.stack([whole_question(w, *e, bind) for e in exs]).T, np.stack([whole_answer(w, rule(*e)) for e in exs]).T)


def whole_learn_sum(w, exs, bind=False):
    X, Y = _whole_xy(w, exs, bind)
    return Y @ X.conj().T


def whole_learn_fit(w, exs, bind=False, lam=LAM):
    return _fit(*_whole_xy(w, exs, bind), lam)


def whole_ask(w, cloud, left, op, right, bind=False):
    return w.read(cloud @ whole_question(w, left, op, right, bind))


# ---- 手繰る雲 ----

def step_views(w, left, op, right, bind):
    """1 歩ごとの見え方。→ [(波, 今の文字, 響き)]。"""
    toks = list(left) + [op] + list(right) + [END]
    bag, out = sum(w[t] for t in toks), []
    for t in toks:
        ring = float(((bag - w[t]) * w[t].conj()).real.mean())
        core = w[t] + ring * w[RING]
        out.append((w[op] * core if bind else core + w[op], t, ring))
    return out


def step_wants(left, op, right):
    """正しい歩き方（学習の手本）。"""
    both = set(left) & set(right) if op == MINUS else set()
    side = lambda s: [SKIP if c in both else COPY for c in s]  # noqa: E731
    return side(left) + [SKIP] + side(right) + [STOP]


def step_learn(w, exs, bind=True, lam=LAM):
    X = np.stack([v for e in exs for v, _, _ in step_views(w, *e, bind)]).T
    Y = np.stack([w[a] for e in exs for a in step_wants(*e)]).T
    return _fit(X, Y, lam)


def step_ask(w, cloud, left, op, right, bind=True):
    """→ (答え, 取った動作の並び)。"""
    out, acts = [], []
    for v, t, _ in step_views(w, left, op, right, bind):
        a = ACTS[int(np.argmax((w.acts.conj() @ (cloud @ v)).real))]
        acts.append(a)
        if a == STOP:
            break
        if a == COPY:
            out.append(t)
    return "".join(out), acts
