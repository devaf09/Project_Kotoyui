"""#2923（predict.md の条件）。python reread.py"""
import sys, json, hashlib
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave"); sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/clock")
import kotoyui_symwave as S, kotoyui_clock as C
H = "/mnt/project-files/kotoyui_results/order60/"
D = 2048; PS = np.asarray(C.primes(15), np.float64); PER = PS[np.arange(D) % 15]; r3 = lambda x: round(float(x), 3)
LARGE = PER >= 17; L = 30; US = list(range(1, L + 1))
ck = lambda t: np.exp(2j * np.pi * t / PER).astype(np.complex64)
def near(a, b, mask=None):
    if mask is None: return float(np.real(np.vdot(b, a))) / D
    return float(np.real(np.vdot(b[mask], a[mask]))) / int(mask.sum())
FILL = ["埋め%d" % i for i in range(40)]; sy = {w: S.sym(w, D) for w in ["X", "Y", "Z"] + FILL}
def seq(core, extra=None):
    s = FILL[:4] + core; s = (s + FILL[4:])[:L]
    if extra: s[extra[1] - 1] = extra[0]
    return s
CASES = {"基準": seq(["X", "Y", "Z"]), "順序の交換": seq(["Y", "X", "Z"]), "同じ語の反復": seq(["X", "X", "Y", "Z"]), "遠くにもう1つのY": seq(["X", "Y", "Z"], ("Y", 25)), "遠くにもう1つのX": seq(["X", "Y", "Z"], ("X", 25)), "対象なし": seq([])}
for k in range(1, 5): CASES["はさむ%d" % k] = seq(["X"] + FILL[35:35 + k] + ["Y", "Z"])
ORIG = {n: sum(sy[w] * ck(i + 1) for i, w in enumerate(s)).astype(np.complex64) for n, s in CASES.items()}
h0 = {n: hashlib.sha256(m.tobytes()).hexdigest() for n, m in ORIG.items()}
def tick(M): c = M * np.conj(sy["埋め0"]); return [(g, round(float(np.real(np.vdot(ck(1 + g), c))) / D, 6), round(float(np.imag(np.vdot(ck(1 + g), c))) / D, 6)) for g in (0, 1, 12, 18)]
t0 = {n: tick(m) for n, m in ORIG.items()}
out = {}
for n, M in ORIG.items():
    s = CASES[n]; cX, cY = M * np.conj(sy["X"]), M * np.conj(sy["Y"])   # 照合用の複製（原本は触らない）
    aX = {u: near(cX, ck(u)) for u in US}; aY = {u: near(cY, ck(u)) for u in US}
    bw = {u: near(cX, ck(u), LARGE) + near(cY, ck(u), LARGE) for u in US}; top = max(US, key=lambda u: bw[u]); lo = hi = top
    while lo - 1 >= 1 and bw[lo - 1] >= bw[top] / 2: lo -= 1
    while hi + 1 <= L and bw[hi + 1] >= bw[top] / 2: hi += 1
    tx = [i + 1 for i, w in enumerate(s) if w == "X"]; ty = [i + 1 for i, w in enumerate(s) if w == "Y"]; o = dict(正しい位置=dict(X=tx, Y=ty, Z=[i + 1 for i, w in enumerate(s) if w == "Z"]), 広い側=dict(最大の位置=top, 範囲=[lo, hi], 幅=hi - lo + 1, 最大の値=r3(bw[top])))
    for rn, R in (("範囲を限る", list(range(lo, hi + 1))), ("範囲を限らない", US)):
        px = max(R, key=lambda u: aX[u]); py = max(R, key=lambda u: aY[u]); c = M * np.conj(ck(py + 1)); v = {w: near(c, sy[w]) for w in sy}; z = max(v, key=lambda w: v[w])
        o[rn] = dict(Xの位置=px, Xの値=r3(aX[px]), Xが合う=(px in tx) if tx else None, Yの位置=py, Yの値=r3(aY[py]), Yが合う=(py in ty) if ty else None, Yが近い方=(py == min(ty)) if ty else None, Yの次の読み=z, その値=r3(v[z]), Zが合う=(z == "Z"), 位置の前後=("X が前" if px < py else "Y が前" if py < px else "同じ"), Xの次点=r3(sorted((aX[u] for u in R), reverse=True)[1]), Yの次点=r3(sorted((aY[u] for u in R), reverse=True)[1]))
    out[n] = o
h1 = {n: hashlib.sha256(m.tobytes()).hexdigest() for n, m in ORIG.items()}; t1 = {n: tick(m) for n, m in ORIG.items()}
res = dict(保護=dict(原本のsha256が前後で一致=(h0 == h1), 刻みだけの読みが前後で一致=(t0 == t1)), 並びごと=out)
json.dump(res, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res["保護"], ensure_ascii=False))
for n, o in out.items():
    print("==", n, o["正しい位置"], o["広い側"])
    for rn in ("範囲を限る", "範囲を限らない"): print("    ", rn, json.dumps(o[rn], ensure_ascii=False))
