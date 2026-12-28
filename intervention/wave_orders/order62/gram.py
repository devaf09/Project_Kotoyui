"""#2931（predict.md の条件）。python gram.py"""
import json, hashlib
G0 = {}; exec(open("/mnt/project-files/kotoyui_results/order61/dayline_b.py").read().split("GAPS = {")[0], G0)
np, S, D, cw, cl, cd, near, L, US, r3 = (G0[k] for k in ("np", "S", "D", "cw", "cl", "cd", "near", "L", "US", "r3"))
H = "/mnt/project-files/kotoyui_results/order62/"
def world(g, rowsdef):
    n = lambda w: "%s@%d" % (w, g); k = [0]
    def f(): k[0] += 1; return n("埋め%d" % k[0])
    rows = {}
    for t, core in rowsdef:
        s = [f() for _ in range(4)] + [n(w) for w in core]; rows[t] = s + [f() for _ in range(L - len(s))]
    words = sorted({w for s in rows.values() for w in s} | {n("X"), n("Y")}); sy = {w: S.sym(w, D) for w in words}
    M = sum(sy[w] * cd(t[0]) * cl(t[1]) * cw(i + 1) for t, s in rows.items() for i, w in enumerate(s)).astype(np.complex64)
    return M, sy, rows, n
def tick(M, sy, rows):
    t, s = sorted(rows.items())[0]; base = M * np.conj(sy[s[0]]); o = []
    for ax in "dlw":
        for gp in (0, 1, 12, 18):
            ref = cd(t[0] + (gp if ax == "d" else 0)) * cl(t[1] + (gp if ax == "l" else 0)) * cw(1 + (gp if ax == "w" else 0)); z = complex(np.vdot(ref, base)) / D; o.append((ax, gp, round(z.real, 6), round(z.imag, 6)))
    return o
def gram(pts): return np.array([[complex(np.vdot(cw(a), cw(b))) / D for b in pts] for a in pts])
def exits(c, sy, u):
    pts = [p for p in (u - 1, u, u + 1) if 1 <= p <= L]; Gm = gram(pts); Gi = np.linalg.inv(Gm); mid = pts.index(u); plain, solved = {}, {}
    for w in sy:
        cc = c * np.conj(sy[w]); s = np.array([complex(np.vdot(cw(p), cc)) / D for p in pts]); plain[w] = float(s[mid].real); solved[w] = float((Gi @ s)[mid].real)
    return plain, solved, float(np.linalg.cond(Gm))
F3 = [((3, 9), []), ((5, 1), [])]
WORLDS = {"基準": ([((3, 2), ["X", "Y", "Z1"]), ((4, 2), [])] + F3, [("時点A", (3, 2), "Z1", "Z2")]),
          "間1・別の日": ([((3, 2), ["X", "Y", "Z1"]), ((4, 2), ["X", "Y", "Z2"])] + F3, [("時点A（前）", (3, 2), "Z1", "Z2"), ("時点B（後）", (4, 2), "Z2", "Z1")]),
          "間1・別の行": ([((3, 2), ["X", "Y", "Z1"]), ((3, 3), ["X", "Y", "Z2"])] + F3, [("時点A（前）", (3, 2), "Z1", "Z2"), ("時点B（後）", (3, 3), "Z2", "Z1")]),
          "反復・Aだけ": ([((3, 2), ["X", "Y", "Y"]), ((4, 2), [])] + F3, [("時点A・位置7を読む", (3, 2), "Y", "Z2")]),
          "反復・間1のBが在る": ([((3, 2), ["X", "Y", "Y"]), ((4, 2), ["X", "Y", "Z2"])] + F3, [("時点A・位置7を読む", (3, 2), "Y", "Z2")]),
          "対象なし": ([((3, 2), []), ((4, 2), [])] + F3, [("時点（日3の行2）", (3, 2), None, None)])}
out = {}; prot = dict(sha=True, tick=True); conds = []
for wn, (rd, reads) in WORLDS.items():
    for tn, t, zt, zo in reads:
        a = dict(py=[], 前=0, 後=0, top前=[], top後=[], v={k: {"前": [], "後": []} for k in ("正答", "もう片方のZ", "Y", "X", "首位")})
        for g in range(8):
            M, sy, rows, n = world(g, rd); h0 = hashlib.sha256(M.tobytes()).hexdigest(); k0 = tick(M, sy, rows)
            c = M * np.conj(cd(t[0])) * np.conj(cl(t[1])); aY = {u: near(c * np.conj(sy[n("Y")]), cw(u)) for u in US}; py = max(US, key=lambda u: aY[u]); a["py"].append(py)
            u = 7 if wn.startswith("反復") else min(py + 1, L); p, s, cn = exits(c, sy, u); conds.append(cn)
            for lab, v in (("前", p), ("後", s)):
                top = max(v, key=lambda w: v[w]); a["top" + lab].append(top.split("@")[0] if top[0] in "XYZ" else "埋め"); a[lab] += int(zt is not None and top == n(zt)); a["v"]["首位"][lab].append(v[top])
                if zt: a["v"]["正答"][lab].append(v[n(zt)])
                if zo and n(zo) in v: a["v"]["もう片方のZ"][lab].append(v[n(zo)])
                if zt != "Y": a["v"]["Y"][lab].append(v[n("Y")])
                a["v"]["X"][lab].append(v[n("X")])
            prot["sha"] &= (hashlib.sha256(M.tobytes()).hexdigest() == h0); prot["tick"] &= (tick(M, sy, rows) == k0)
        rg = lambda xs: [r3(min(xs)), r3(max(xs))] if xs else None; cnt = lambda xs: {k: xs.count(k) for k in sorted(set(xs))}
        out[wn + "・" + tn] = dict(入口のYの位置=cnt(a["py"]), 出口の首位が正答_前=a["前"], 出口の首位が正答_後=a["後"], 出口の語_前=cnt(a["top前"]), 出口の語_後=cnt(a["top後"]),
                                 値={k: {lab: rg(v[lab]) for lab in ("前", "後")} for k, v in a["v"].items()}, 正答の値の揺れ={lab: (r3(np.std(a["v"]["正答"][lab])) if a["v"]["正答"][lab] else None) for lab in ("前", "後")})
G3 = gram([6, 7, 8]); Gi = np.linalg.inv(G3)
res = dict(保護=dict(原本のsha256が前後で一致=bool(prot["sha"]), 軸ごとの刻みだけの読みが前後で一致=bool(prot["tick"])), 行列=dict(条件数の幅=[r3(min(conds)), r3(max(conds))], 隣との内積=[r3(G3[1, 0].real), r3(G3[1, 0].imag)], 二つ隣との内積=[r3(G3[0, 2].real), r3(G3[0, 2].imag)], 真ん中を読む行の大きさ=r3(np.linalg.norm(Gi[1]))), 条件ごと=out)
json.dump(res, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res["保護"], ensure_ascii=False), json.dumps(res["行列"], ensure_ascii=False))
for k, v in out.items(): print("==", k, json.dumps(v, ensure_ascii=False))
