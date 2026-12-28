"""#2927 の追加（predict_b.md の条件。軸ごとの素数の割り当てを独立にする）。python dayline_b.py"""
import sys, json, hashlib
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave"); sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/clock")
import kotoyui_symwave as S, kotoyui_clock as C
H = "/mnt/project-files/kotoyui_results/order61/"
D = 2048; PS = np.asarray(C.primes(15), np.float64); I = np.arange(D); r3 = lambda x: round(float(x), 3)
RNG = np.random.default_rng(61); PW = PS[I % 15]; PL = PS[RNG.integers(0, 15, D)]; PD = PS[RNG.integers(0, 15, D)]; LARGE = PW >= 17; L = 12; US = list(range(1, L + 1))
mk = lambda P: (lambda t: np.exp(2j * np.pi * t / P).astype(np.complex64))
cw, cl, cd = mk(PW), mk(PL), mk(PD)
def near(a, b, mask=None):
    if mask is None: return float(np.real(np.vdot(b, a))) / D
    return float(np.real(np.vdot(b[mask], a[mask]))) / int(mask.sum())
GAPS = {"別の日・間1": ((3, 2), (4, 2)), "別の日・間7": ((3, 2), (10, 2)), "別の行・間1": ((3, 2), (3, 3)), "別の行・間4": ((3, 2), (3, 6))}
def world(g, tA, tB, one):
    n = lambda w: "%s@%d" % (w, g); k = [0]
    def f(): k[0] += 1; return n("埋め%d" % k[0])
    def line(core): s = [f() for _ in range(4)] + core; return s + [f() for _ in range(L - len(s))]
    rows = {tA: line([n("X"), n("Y"), n("Z1")]), tB: line(([f(), f()] if one else [n("X"), n("Y")]) + [n("Z2")]), (tA[0], tA[1] + 7): line([]), (tB[0] + 1, 1): line([])}
    words = sorted({w for s in rows.values() for w in s} | {n("X"), n("Y")}); sy = {w: S.sym(w, D) for w in words}
    M = sum(sy[w] * cd(t[0]) * cl(t[1]) * cw(i + 1) for t, s in rows.items() for i, w in enumerate(s)).astype(np.complex64)
    return M, sy, rows, n
def tick(M, sy, rows):
    t, s = sorted(rows.items())[0]; base = M * np.conj(sy[s[0]]); o = []
    for ax in "dlw":
        for gp in (0, 1, 12, 18):
            ref = cd(t[0] + (gp if ax == "d" else 0)) * cl(t[1] + (gp if ax == "l" else 0)) * cw(1 + (gp if ax == "w" else 0)); z = complex(np.vdot(ref, base)) / D; o.append((ax, gp, round(z.real, 6), round(z.imag, 6)))
    return o
def read(M, sy, n, t, limit):
    c = M if t is None else M * np.conj(cd(t[0])) * np.conj(cl(t[1]))      # 照合用の複製
    cX, cY = c * np.conj(sy[n("X")]), c * np.conj(sy[n("Y")]); aX = {u: near(cX, cw(u)) for u in US}; aY = {u: near(cY, cw(u)) for u in US}
    R = US
    if limit:
        bw = {u: near(cX, cw(u), LARGE) + near(cY, cw(u), LARGE) for u in US}; top = max(US, key=lambda u: bw[u]); lo = hi = top
        while lo - 1 >= 1 and bw[lo - 1] >= bw[top] / 2: lo -= 1
        while hi + 1 <= L and bw[hi + 1] >= bw[top] / 2: hi += 1
        R = list(range(lo, hi + 1))
    px = max(R, key=lambda u: aX[u]); py = max(R, key=lambda u: aY[u]); e = c * np.conj(cw(py + 1)); v = {w: near(e, sy[w]) for w in sy}; z = max(v, key=lambda w: v[w])
    return dict(px=px, py=py, ax=aX[px], ay=aY[py], z=z.split("@")[0], zv=v[z], z1=v[n("Z1")], z2=v[n("Z2")])
out = {}; prot = dict(sha=True, tick=True)
for gn, (tA, tB) in GAPS.items():
    for one in (False, True):
        cn = gn + ("・片方だけ" if one else ""); agg = {}
        for g in range(8):
            M, sy, rows, n = world(g, tA, tB, one); h0 = hashlib.sha256(M.tobytes()).hexdigest(); k0 = tick(M, sy, rows)
            for tn, t, zt in (("時点A", tA, "Z1"), ("時点B", tB, "Z2"), ("指定なし", None, None), ("報告の無い時点", (20, 9), None)):
                for ln, lim in (("範囲あり", True), ("範囲なし", False)):
                    r = read(M, sy, n, t, lim); a = agg.setdefault(tn + "・" + ln, dict(X=0, Y=0, Z=0, ax=[], ay=[], zv=[], z1=[], z2=[], zs=[]))
                    a["X"] += int(r["px"] == 5); a["Y"] += int(r["py"] == 6); a["Z"] += int(zt is not None and r["z"] == zt)
                    for k2 in ("ax", "ay", "zv", "z1", "z2"): a[k2].append(r[k2])
                    a["zs"].append(r["z"])
            prot["sha"] &= (hashlib.sha256(M.tobytes()).hexdigest() == h0); prot["tick"] &= (tick(M, sy, rows) == k0)
        rg = lambda xs: [r3(min(xs)), r3(max(xs))]
        out[cn] = {k: dict(Xの位置が5=a["X"], Yの位置が6=a["Y"], 出口がその時点のZ=a["Z"], 入口X=rg(a["ax"]), 入口Y=rg(a["ay"]), 出口の首位の値=rg(a["zv"]), Z1の値=rg(a["z1"]), Z2の値=rg(a["z2"]), 出口の語={k3: sum(1 for x in a["zs"] if (x if x[0] in "XYZ" else "埋め") == k3) for k3 in sorted(set(x if x[0] in "XYZ" else "埋め" for x in a["zs"]))}) for k, a in agg.items()}
cross = r3(near(cd(2) * cl(-1), cd(0) * cl(0))); ker = {ax: {gp: r3(near(f(gp), f(0))) for gp in (1, 4, 7)} for ax, f in (("日", cd), ("行", cl), ("語の位置", cw))}
res = dict(保護=dict(原本のsha256が前後で一致=bool(prot["sha"]), 軸ごとの刻みだけの読みが前後で一致=bool(prot["tick"])), 核の値=ker, 日2と行マイナス1を同時にずらした核=cross, 条件ごと=out)
json.dump(res, open(H + "result_b.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res["保護"], ensure_ascii=False), json.dumps(ker, ensure_ascii=False), cross)
for cn, o in out.items():
    print("==", cn)
    for k, v in o.items(): print("   ", k, json.dumps(v, ensure_ascii=False))
