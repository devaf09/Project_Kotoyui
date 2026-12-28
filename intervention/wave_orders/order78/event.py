import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/clock", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory"]
import kotoyui_symwave as S, kotoyui_clock as C, kotoyui_wavememory as W
D, NB, SEEDS, QUADS, T0, GAPS = 2048, 32, (50, 51), 8, 100, (1, 17)
PS = C.primes(15)
def sym(n): return S.sym(n, D).astype(np.complex128)
def ck(t): return C.clock(t, PS, D).astype(np.complex128)
def top_ok(sc, j):
    m = sc.max(); return bool(sc[j] == m and (sc == m).sum() == 1)
rows = []
for sd in SEEDS:
    for q in range(QUADS):
        tg = "種%d組%d" % (sd, q)
        nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
        sp = sym("話者甲#" + tg); sup, con = sym("支持#" + tg), sym("反証#" + tg); E = {e: sym("出来事%s#%s" % (e, tg)) for e in "XYZ"}; cands = np.stack(th + [sup, con])
        base = W.Memory("W01", [sym("初期#" + tg)])
        for j in range(NB): base.write(nm[j], th[j])
        bok = [top_ok(base.read(nm[j], cands), j) for j in range(NB)]
        for g in GAPS:
            t1 = T0 + g
            for form in ("刻みのみ", "刻み+出来事"):
                key = (lambda t, e: sp * ck(t) * E[e]) if form == "刻み+出来事" else (lambda t, e: sp * ck(t))
                for other in ("X", "Y"):
                    m = W.Memory("W01", [sym("初期#" + tg)])
                    for j in range(NB): m.write(nm[j], th[j])
                    m.write(key(T0, "X"), sup); m.write(key(t1, other), con)
                    r = dict(種=sd, 組=q, 間隔=g, 形=form, 反証の件="同じ X" if other == "X" else "別の Y", 喪失=sum(1 for j in range(NB) if bok[j] and not top_ok(m.read(nm[j], cands), j)))
                    Q = {"t0,X": key(T0, "X"), "t1,X": key(t1, "X"), "t1,Y": key(t1, "Y"), "t0,Y": key(T0, "Y"), "t0,Z": key(T0, "Z"), "t1,Z": key(t1, "Z"),
                         "t0,出来事なし": sp * ck(T0), "t1,出来事なし": sp * ck(t1), "話者だけ": sp}
                    for lab, k in Q.items():
                        sc = m.read(k, cands); r[lab] = [float(sc[NB]), float(sc[NB + 1])]
                    rows.append(r)
summ = {"刻みの近さ": {g: round(C.clock_near(T0, T0 + g, PS, D), 4) for g in GAPS}}
LABS = ["t0,X", "t1,X", "t1,Y", "t0,Y", "t0,Z", "t1,Z", "t0,出来事なし", "t1,出来事なし", "話者だけ"]
for g in GAPS:
    for form in ("刻みのみ", "刻み+出来事"):
        for o in ("同じ X", "別の Y"):
            rr = [r for r in rows if r["間隔"] == g and r["形"] == form and r["反証の件"] == o]
            e = {lab: dict(支持=[round(float(np.mean([r[lab][0] for r in rr])), 3), round(min(r[lab][0] for r in rr), 3), round(max(r[lab][0] for r in rr), 3)],
                           反証=[round(float(np.mean([r[lab][1] for r in rr])), 3), round(min(r[lab][1] for r in rr), 3), round(max(r[lab][1] for r in rr), 3)]) for lab in LABS}
            e["喪失"] = sum(r["喪失"] for r in rr); e["件"] = len(rr); summ["間隔%d %s %s" % (g, form, o)] = e
            print(g, form, o, "|", " ".join("%s 支%.2f 反%.2f" % (lab, e[lab]["支持"][0], e[lab]["反証"][0]) for lab in LABS), "| 喪失", e["喪失"], "| t0X反 範囲", e["t0,X"]["反証"][1:], "t0Z支 範囲", e["t0,Z"]["支持"][1:])
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 組=QUADS, t0=T0, 間隔=list(GAPS), 素数=PS, 値の並び="[平均, 最小, 最大]"), まとめ=summ, 行=rows), open("/mnt/project-files/kotoyui_results/order78/result.json", "w"), ensure_ascii=False, indent=1)
