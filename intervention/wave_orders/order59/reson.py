"""#2917（predict.md の条件）。python reson.py"""
import sys, json, hashlib
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave"); sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/clock")
import kotoyui_symwave as S, kotoyui_clock as C
H = "/mnt/project-files/kotoyui_results/order59/"
D = 2048; PS = np.asarray(C.primes(15), np.float64); PER = PS[np.arange(D) % 15]; r3 = lambda x: round(float(x), 3)
SMALL = PER <= 13; LARGE = PER >= 17; L = 14; US = list(range(1, L + 1))
ck = lambda t: np.exp(2j * np.pi * t / PER).astype(np.complex64)
def near(a, b, mask=None):
    if mask is None: return float(np.real(np.vdot(b, a))) / D
    return float(np.real(np.vdot(b[mask], a[mask]))) / int(mask.sum())
sy = {w: S.sym(w, D) for w in ["X", "Y", "Z"] + ["埋め%d" % i for i in range(20)]}
def build(seq): return sum(sy[w] * ck(i + 1) for i, w in enumerate(seq)).astype(np.complex64)
def fill(core, at=4):
    f = ["埋め%d" % i for i in range(20)]; seq = f[:at] + core; return (seq + f[at:])[:L]
CASES = {"基準": fill(["X", "Y", "Z"]), "順序の交換": fill(["Y", "X", "Z"]), "同じ語の反復": fill(["X", "X", "Y", "Z"]), "対象なし": fill([])}
for k in range(1, 5): CASES["はさむ%d" % k] = fill(["X"] + ["埋め%d" % (15 + i) for i in range(k)] + ["Y", "Z"])
KS = {d: near(ck(d), ck(0), SMALL) for d in range(-L, L + 1)}
def prof(M, w, mask=None): c = M * np.conj(sy[w]); return {u: near(c, ck(u), mask) for u in range(0, L + 3)}
def methods(M):
    aX, aY = prof(M, "X"), prof(M, "Y"); e = {}
    e["ア 一括"] = {u: aX[u] + aY[u + 1] for u in US}
    t_est = max(US, key=lambda u: e["ア 一括"][u])
    def wide(t):
        cX = M * np.conj(sy["X"]) * np.conj(ck(t)); cY = M * np.conj(sy["Y"]) * np.conj(ck(t + 1))
        return {u: near(cX, ck((u - t) / 2.0)) + near(cY, ck((u - t) / 2.0)) for u in US}
    e["イ 広げた核（校正: t を渡す）"] = wide(5); e["イ 広げた核（試験: t を自分で決める）"] = wide(t_est)
    xs, ys, xl, yl = prof(M, "X", SMALL), prof(M, "Y", SMALL), prof(M, "X", LARGE), prof(M, "Y", LARGE)
    e["ウ 二群の並列の和"] = {u: ((xs[u] + ys[u + 1]) + (xl[u] + yl[u + 1])) / 2 for u in US}
    el = {u: xl[u] + yl[u + 1] for u in US}
    e["エ 直列（線形）"] = {u: sum(el[v] * KS[u - v] for v in US) for u in US}
    e["オ 直列（中間だけ非線形）"] = {u: sum(max(el[v], 0.0) ** 2 * KS[u - v] for v in US) for u in US}
    e["カ 積（別の条件）"] = {u: aX[u] * aY[u + 1] for u in US}
    return e, t_est
def zread(M, u):
    c = M * np.conj(ck(u)); v = {w: near(c, sy[w]) for w in sy}; return max(v, key=lambda w: v[w])
# 保護の確かめ（前）
ORIG = {n: build(s) for n, s in CASES.items()}; h0 = {n: hashlib.sha256(m.tobytes()).hexdigest() for n, m in ORIG.items()}
def tick_read(M):
    o = {}
    for gap in (1, 12, 18):
        if 5 + gap > 30: continue
        z = complex(np.vdot(ck(5), M * np.conj(sy["X"]) * np.conj(ck(5 + gap)) * 0 + ck(5) * 0 + (M * np.conj(sy["X"])) * np.conj(ck(5 + gap)) * ck(5))) / D
        pr = prof(M, "X"); o[gap] = (max(pr, key=lambda u: pr[u]), round(z.real, 6), round(z.imag, 6))
    return o
t0 = {n: tick_read(m) for n, m in ORIG.items()}
out = {}; base_peak = {}
for n, M in ORIG.items():
    e, t_est = methods(M); o = {}
    for mn, pr in e.items():
        top = max(US, key=lambda u: pr[u]); mx = pr[top]; half = [u for u in US if pr[u] >= mx / 2]
        lo = top; hi = top
        while lo - 1 in half: lo -= 1
        while hi + 1 in half: hi += 1
        o[mn] = dict(首位の位置=top, 首位の値=r3(mx), 半分の高さの幅=hi - lo + 1, 偽の山=r3(max(pr[u] for u in US if abs(u - top) >= 2)), 同点=sum(1 for u in US if u != top and abs(pr[u] - mx) < 1e-6), Zの位置の読み=zread(M, top + 2), 並び={u: r3(pr[u]) for u in range(2, 11)})
        if n == "基準": base_peak[mn] = mx
    o["自分で決めた t"] = t_est; out[n] = o
h1 = {n: hashlib.sha256(m.tobytes()).hexdigest() for n, m in ORIG.items()}; t1 = {n: tick_read(m) for n, m in ORIG.items()}
summ = {}
for mn in base_peak:
    b = out["基準"][mn]
    keep = [k for k in range(1, 5) if out["はさむ%d" % k][mn]["首位の位置"] == 5]
    summ[mn] = dict(基準の首位の値=b["首位の値"], 半分の高さの幅=b["半分の高さの幅"], 偽の山=b["偽の山"], 同点=b["同点"], 基準のZ=b["Zの位置の読み"],
                    はさむ時_Xの位置が首位に残るk=keep, はさむ時_Xの位置の値の割合={k: r3(out["はさむ%d" % k][mn]["並び"][5] / base_peak[mn]) for k in range(1, 5)},
                    順序の交換_最大の割合=r3(out["順序の交換"][mn]["首位の値"] / base_peak[mn]), 順序の交換_首位の位置=out["順序の交換"][mn]["首位の位置"], 同じ語の反復_首位の位置=out["同じ語の反復"][mn]["首位の位置"], 同じ語の反復_Z=out["同じ語の反復"][mn]["Zの位置の読み"],
                    対象なし_最大=out["対象なし"][mn]["首位の値"], 対象なし_割合=r3(out["対象なし"][mn]["首位の値"] / base_peak[mn]))
res = dict(保護=dict(原本のsha256が前後で一致=(h0 == h1), 刻みだけの読みが前後で一致=(t0 == t1), 基準の原本の先頭=h0["基準"][:12]), 核の値=dict(一括={d: r3(near(ck(d), ck(0))) for d in (0.5, 1, 1.5, 2, 3)}, 小さい群={d: r3(KS[d]) for d in (1, 2, 3, 6)}, 大きい群={d: r3(near(ck(d), ck(0), LARGE)) for d in (1, 2, 3, 6)}), まとめ=summ, 並びごと=out)
json.dump(res, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res["保護"], ensure_ascii=False)); print(json.dumps(res["核の値"], ensure_ascii=False))
for k, o in summ.items(): print("==", k, json.dumps(o, ensure_ascii=False))
