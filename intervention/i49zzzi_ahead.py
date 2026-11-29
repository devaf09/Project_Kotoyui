"""I49zzzi: 内面の波から、先の文の向きを読めるか（持ち主の案、追記 20。未確定の試し。数えるだけ）。

持ち主の案: 内面の波の変化を 1 つの大きな波の動きとして先を読み、連続性を一時的にでも持てるか。
ここでは、外の予想の仕組みを使う前の物差しを作る。器（I49a の Vessel）の式は
  S ← (1 − a) S + a・感度・x
なので、先の内面は「今の内面が薄れた物」と「これから聞く文の和」で決まる。前の方は式で分かる。
だから問いは「これから聞く h 文の向きを、今の内面からどれだけ言い当てられるか」になる。

読み方（どれも前半で数え、後半で測る。後半の答えは見ない）:
  平均の向き          前半の文の平均（何も知らない時の床）
  今の文を置く        直前の文をそのまま置く
  器の全体            波 20 本の和
  入力なしで進めた全体  入力なしで h 刻み進めた時の、波 20 本の和（速い波ほど薄れる）
  波 1 本             前半で一番良かった 1 本
  波の混ぜ方          波 20 本の向きの混ぜ方を、最小二乗で決める（係数 20 個）
  向きの移り（文）      文の向きを主な R 本の軸に写し、今の文 → 先の文 の移りを最小二乗で決める
  向きの移り（文と波）  同じ移りを、今の文と波 3 本（半減期が 4・32・256 に近い物）から決める

測る物（先の h 文の和の向き y に対して）:
  近さ    読みと y の cos の実部の平均
  見分け  本物の y と、後半の別の所の y（CANDS − 1 個、黄金比で選ぶ）を並べた時、本物が上に来る割合（当てずっぽう .5）
  1 位    本物が 1 位になる割合（当てずっぽう 1 / CANDS）
  切れ目  marks が有れば、h = 1 の外れ（1 − cos）が、区切りの直後の文で大きいか（AUC）

手で置く物: 先の文の数 HORIZONS、軸の数 R、比べる数 CANDS、測る所の上限 points、波 3 本の半減期（4・32・256）、前半と後半の分け方（半分）。
乱数は使わない（選ぶ所は黄金比）。
"""
from __future__ import annotations

import numpy as np

from i49a_inner_vessel import Vessel

HORIZONS = (1, 4, 16)
R = 64
CANDS = 100
PICK_HALF = (4.0, 32.0, 256.0)
PHI = 0.6180339887498949
NAMES = ("平均の向き", "今の文を置く", "器の全体", "入力なしで進めた全体", "波 1 本", "波の混ぜ方",
         "向きの移り（文）", "向きの移り（文と波）")


def unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.where(n > 0, v / np.where(n > 0, n, 1), 0).astype(np.complex64)


def ahead(X, h):
    """Y[t] = X[t+1] … X[t+h] の和の向き。t は 0 … T − h − 1。"""
    c = np.concatenate([np.zeros((1, X.shape[1]), dtype=np.complex128), np.cumsum(X, axis=0, dtype=np.complex128)])
    return unit(c[h + 1:] - c[1:len(X) - h + 1])


def axes(X, r):
    """主な r 本の軸（列が軸、D × r）。前半の文だけから作る。"""
    g = X.T @ X.conj()                                  # Σ x x^H（軸 p は Σ |<p, x>|² を大きくする向き）
    w, v = np.linalg.eigh(g)
    return v[:, ::-1][:, :min(r, X.shape[1])].astype(np.complex64)


def solve(G, B):
    return np.linalg.lstsq(G, B, rcond=None)[0]


def golden(n, k, skip):
    """0 … n − 1 から、黄金比の歩みで k 個（skip に入る物は除く）。"""
    out, i, x = [], 0, 0.0
    while len(out) < k and i < 8 * n:
        x = (x + PHI) % 1.0
        j = int(x * n)
        i += 1
        if j not in skip and j not in out:
            out.append(j)
    return out


def auc(pos, neg):
    pos, neg = np.asarray(pos, dtype=np.float64), np.asarray(neg, dtype=np.float64)
    if not len(pos) or not len(neg):
        return None
    a = np.concatenate([pos, neg])
    _, inv, cnt = np.unique(a, return_inverse=True, return_counts=True)
    top = np.cumsum(cnt)
    rank = (top - (cnt - 1) / 2.0)[inv]                 # 同じ値は順位の平均
    return float((rank[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def bands_of(v):
    n = v.act()
    return unit(v.S), n


def measure(X, marks=None, horizons=HORIZONS, r=R, cands=CANDS, points=2000, bands=20, longest=1024.0, say=None):
    """X: 文の向き（T × D、長さ 1）。marks: 文ごとの区切りの印（真なら区切りの直後）。返り値は数だけの dict。"""
    X = np.asarray(X, dtype=np.complex64)
    T, D = X.shape
    half = T // 2
    H = max(horizons)
    Y = {h: ahead(X, h) for h in horizons}
    P = axes(X[:half], r)
    Z = X @ P.conj()                                    # 文の向きを軸に写した物（T × r）
    mean = unit(X[:half].sum(0))
    v = Vessel(D, bands=bands, longest=longest)
    pick = [int(np.abs(np.log(v.half) - np.log(p)).argmin()) for p in PICK_HALF]
    N, rr = v.N, P.shape[1]
    F = rr * (1 + len(pick))
    gram = np.zeros((N, N), dtype=np.complex128)
    bmix = {h: np.zeros(N, dtype=np.complex128) for h in horizons}
    best = {h: np.zeros(N) for h in horizons}
    gz, bz = np.zeros((rr, rr), dtype=np.complex128), {h: np.zeros((rr, rr), dtype=np.complex128) for h in horizons}
    gf, bf = np.zeros((F, F), dtype=np.complex128), {h: np.zeros((F, rr), dtype=np.complex128) for h in horizons}

    def feat(t, U):
        return np.concatenate([Z[t]] + [U[k] @ P.conj() for k in pick])

    # ---- 前半: 数える ----
    for t in range(half):
        v.hear(X[t])
        if t + H >= half:                                # 先の文が後半にかかる所は数えない
            continue
        U, _ = bands_of(v)
        gram += U.conj() @ U.T
        f = feat(t, U)
        gz += np.outer(Z[t].conj(), Z[t])
        gf += np.outer(f.conj(), f)
        for h in horizons:
            y = Y[h][t]
            d = U.conj() @ y                              # <u_k, y>
            bmix[h] += d
            best[h] += d.real
            yz = y @ P.conj()
            bz[h] += np.outer(Z[t].conj(), yz)
            bf[h] += np.outer(f.conj(), yz)
        if say and t % 1000 == 0:
            say(f"前半 {t} / {half}")
    cmix = {h: solve(gram, bmix[h]) for h in horizons}
    kbest = {h: int(best[h].argmax()) for h in horizons}
    az = {h: solve(gz, bz[h]) for h in horizons}
    af = {h: solve(gf, bf[h]) for h in horizons}

    # ---- 後半: 測る ----
    last = T - H - 1
    test = list(range(half, last + 1))
    step = max(1, -(-len(test) // int(points)))
    chosen = set(test[::step])
    res = {h: {n: dict(近さ=[], 見分け=[], 一位=[]) for n in NAMES} for h in horizons}
    miss = {n: [] for n in NAMES}
    mk = []
    tl = np.asarray(test)
    for t in range(half, last + 1):
        v.hear(X[t])
        full = t in chosen
        if not full and marks is None:
            continue
        U, n = bands_of(v)
        f = feat(t, U)
        for h in (horizons if full else (1,) if 1 in horizons else ()):
            keep = (1.0 - v.a.astype(np.float64)) ** h
            p = {
                "平均の向き": mean,
                "今の文を置く": X[t],
                "器の全体": v.S.sum(0),
                "入力なしで進めた全体": (keep[:, None] * v.S).sum(0),
                "波 1 本": U[kbest[h]],
                "波の混ぜ方": cmix[h] @ U,
                "向きの移り（文）": (Z[t] @ az[h]) @ P.T,
                "向きの移り（文と波）": (f @ af[h]) @ P.T,
            }
            Pm = unit(np.stack([p[k] for k in NAMES]))
            if h == 1 and marks is not None:
                s1 = (Pm.conj() @ X[t + 1]).real
                for i, k in enumerate(NAMES):
                    miss[k].append(1.0 - float(s1[i]))
                mk.append(bool(marks[t + 1]))
            if not full:
                continue
            skip = set(range(t - half - h, t - half + h + 1))
            idx = tl[golden(len(tl), cands - 1, skip)]
            C = np.concatenate([Y[h][t][None], Y[h][idx]])   # 0 番が本物
            S = (Pm.conj() @ C.T).real                       # 読み × 候補
            for i, k in enumerate(NAMES):
                s = S[i]
                res[h][k]["近さ"].append(float(s[0]))
                res[h][k]["見分け"].append(float(((s[1:] < s[0]).sum() + 0.5 * (s[1:] == s[0]).sum()) / (len(s) - 1)))
                res[h][k]["一位"].append(float(s[0] > s[1:].max()))
        if say and (t - half) % 1000 == 0:
            say(f"後半 {t - half} / {len(test)}")
    out = dict(文の数=T, 幅=D, 前半=half, 測った所=len(chosen), 軸の数=rr, 比べる数=cands, 当てずっぽうの一位=1.0 / cands,
               波の半減期=[round(float(x), 2) for x in v.half], 選んだ波=[round(float(v.half[k]), 2) for k in pick], 先={})
    for h in horizons:
        out["先"][str(h)] = {k: {m: round(float(np.mean(x)), 4) for m, x in res[h][k].items()} for k in NAMES}
        out["先"][str(h)]["波 1 本"]["半減期"] = round(float(v.half[kbest[h]]), 2)
        out["先"][str(h)]["波の混ぜ方"]["係数の大きさ"] = [round(float(abs(c)), 3) for c in cmix[h]]
    if marks is not None and mk:
        m = np.asarray(mk)
        out["切れ目"] = dict(区切りの直後=int(m.sum()), それ以外=int((~m).sum()),
                          見分け={k: (None if (a := auc(np.asarray(miss[k])[m], np.asarray(miss[k])[~m])) is None else round(a, 4)) for k in NAMES})
    return out


def shuffled(X):
    """決まりの無い世界: 文の順を、黄金比の 2 次の歩みで並べ替える。"""
    n = len(X)
    i = np.arange(n, dtype=np.float64)
    order = np.argsort((i * i * PHI) % 1.0, kind="mergesort")      # 1 次の歩みだと「近い所を避ける」並びになるので 2 次にする
    return np.asarray(X)[order]


OUT_NAMES = ("今の文を置く", "今の文を置く（同じ軸の中）", "文脈の平均（同じ軸の中）", "外の仕組み（まとめて）", "外の仕組み（1 本ずつ）")
IN_NAMES = ("式（入力なしで進める）", "外の仕組み（まとめて）", "外の仕組み（1 本ずつ）")


def measure_outside(X, forecast, horizons=HORIZONS, r=16, cands=CANDS, points=200, context=512, bands=20, longest=1024.0, say=None):
    """外の予想の仕組み（グラフの先を読む物）を、同じ問いに当てる。

    forecast(ctxs, H, joint) : ctxs は (本数 × 長さ) の実数の並びの list。返り値は (本数 × H) の list。
      joint が真なら、1 つの並びの中の全部の本を一緒に読ませる。偽なら 1 本ずつ。
    渡すのは 2 種類の並び（どちらも、前半で作った主な r 本の軸に写した実部と虚部、2r 本）:
      文の向きの並び   → 先の h 文の向きを言い当てる（見分け。measure と同じ測り方）
      内面の全体の並び → h 刻み先の内面を言い当てる（誤差の比。置くだけ = 1。小さいほど良い）
    """
    X = np.asarray(X, dtype=np.complex64)
    T, D = X.shape
    half, H = T // 2, max(horizons)
    Y = {h: ahead(X, h) for h in horizons}
    P = axes(X[:half], r)
    rr = P.shape[1]
    Z = X @ P.conj()
    v = Vessel(D, bands=bands, longest=longest)
    Wz = np.zeros((T, rr), dtype=np.complex64)             # 内面の全体を軸に写した物
    last = T - H - 1
    test = list(range(half, last + 1))
    step = max(1, -(-len(test) // int(points)))
    chosen = test[::step]
    cs = set(chosen)
    Bz = {}
    for t in range(T):
        v.hear(X[t])
        Wz[t] = v.S.sum(0) @ P.conj()
        if t in cs:
            Bz[t] = v.S @ P.conj()                         # 波ごと（N × r）
    keep = {h: (1.0 - v.a.astype(np.float64)) ** h for h in horizons}

    def real(z):                                           # (長さ × r) → (2r × 長さ)
        return np.concatenate([z.real.T, z.imag.T]).astype(np.float32)

    def cplx(f):                                           # (2r × H) → (H × r)
        f = np.asarray(f, dtype=np.float64)
        return (f[:rr] + 1j * f[rr:]).T

    cz = [real(Z[max(0, t - context + 1): t + 1]) for t in chosen]
    cw = [real(Wz[max(0, t - context + 1): t + 1]) for t in chosen]
    fz, fw = {}, {}
    for joint in (True, False):
        fz[joint] = forecast(cz, H, joint)
        if say:
            say(f"文の向き {'まとめて' if joint else '1 本ずつ'} 済み")
        fw[joint] = forecast(cw, H, joint)
        if say:
            say(f"内面 {'まとめて' if joint else '1 本ずつ'} 済み")
    res = {h: {n: dict(近さ=[], 見分け=[], 一位=[]) for n in OUT_NAMES} for h in horizons}
    err = {h: {n: [] for n in IN_NAMES} for h in horizons}
    tl = np.asarray(test)
    for i, t in enumerate(chosen):
        lo = max(0, t - context + 1)
        for h in horizons:
            p = {
                "今の文を置く": X[t],
                "今の文を置く（同じ軸の中）": Z[t] @ P.T,
                "文脈の平均（同じ軸の中）": Z[lo: t + 1].sum(0) @ P.T,
                "外の仕組み（まとめて）": cplx(fz[True][i])[:h].sum(0) @ P.T,
                "外の仕組み（1 本ずつ）": cplx(fz[False][i])[:h].sum(0) @ P.T,
            }
            Pm = unit(np.stack([p[k] for k in OUT_NAMES]))
            skip = set(range(t - half - h, t - half + h + 1))
            idx = tl[golden(len(tl), cands - 1, skip)]
            C = np.concatenate([Y[h][t][None], Y[h][idx]])
            S = (Pm.conj() @ C.T).real
            for j, k in enumerate(OUT_NAMES):
                s = S[j]
                res[h][k]["近さ"].append(float(s[0]))
                res[h][k]["見分け"].append(float(((s[1:] < s[0]).sum() + 0.5 * (s[1:] == s[0]).sum()) / (len(s) - 1)))
                res[h][k]["一位"].append(float(s[0] > s[1:].max()))
            true = Wz[t + h]
            base = float(np.linalg.norm(Wz[t] - true))
            if base > 0:
                q = {
                    "式（入力なしで進める）": (keep[h][:, None] * Bz[t]).sum(0),
                    "外の仕組み（まとめて）": cplx(fw[True][i])[h - 1],
                    "外の仕組み（1 本ずつ）": cplx(fw[False][i])[h - 1],
                }
                for k in IN_NAMES:
                    err[h][k].append(float(np.linalg.norm(q[k] - true)) / base)
    out = dict(文の数=T, 幅=D, 前半=half, 測った所=len(chosen), 軸の数=rr, 文脈の長さ=int(context), 比べる数=cands,
               当てずっぽうの一位=1.0 / cands, 先={}, 内面の先の誤差の比={})
    for h in horizons:
        out["先"][str(h)] = {k: {m: round(float(np.mean(x)), 4) for m, x in res[h][k].items()} for k in OUT_NAMES}
        out["内面の先の誤差の比"][str(h)] = {k: round(float(np.median(err[h][k])), 4) for k in IN_NAMES}
    return out


def repeat_last(ctxs, H, joint):
    """確かめ用の読み方: 最後の値をそのまま置く。"""
    return [np.repeat(np.asarray(c)[:, -1:], H, axis=1) for c in ctxs]
