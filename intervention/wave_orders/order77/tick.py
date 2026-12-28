import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/clock", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory"]
import kotoyui_symwave as S, kotoyui_clock as C, kotoyui_wavememory as W
D, NB, SEEDS, QUADS, T0, GAPS = 2048, 32, (48, 49), 8, 100, (1, 2, 3, 5, 7, 13, 17, 30)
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
        sp = sym("話者甲#" + tg); sup, con = sym("支持#" + tg), sym("反証#" + tg); cands = np.stack(th + [sup, con])
        def build(ws):
            m = W.Memory("W01", [sym("初期#" + tg)])
            for j in range(NB): m.write(nm[j], th[j])
            for t, v in ws: m.write(sp * ck(t), v)
            return m
        base = build([]); bok = [top_ok(base.read(nm[j], cands), j) for j in range(NB)]
        for g in GAPS:
            t1, tu = T0 + g, T0 + g + 6
            for cond, ws in (("同刻", [(T0, sup), (T0, con)]), ("別刻", [(T0, sup), (t1, con)]), ("なし", [])):
                m = build(ws); r = dict(種=sd, 組=q, 間隔=g, 条件=cond, 喪失=sum(1 for j in range(NB) if bok[j] and not top_ok(m.read(nm[j], cands), j)))
                for lab, t in (("t0", T0), ("t1", t1), ("tu", tu)):
                    sc = m.read(sp * ck(t), cands); r[lab] = dict(支持=float(sc[NB]), 反証=float(sc[NB + 1]))
                    exp_s = sum(C.clock_near(t, tw, PS, D) for tw, v in ws if v is sup); exp_c = sum(C.clock_near(t, tw, PS, D) for tw, v in ws if v is con)
                    r[lab]["近さからの見込み"] = dict(支持=exp_s, 反証=exp_c)
                rows.append(r)
summ = {"刻みの近さ": {g: round(C.clock_near(T0, T0 + g, PS, D), 4) for g in sorted(set(list(GAPS) + [6] + [g + 6 for g in GAPS]))}}
def stat(v): return dict(平均=round(float(np.mean(v)), 3), 最小=round(min(v), 3), 最大=round(max(v), 3))
for g in GAPS:
    e = {}
    for cond in ("同刻", "別刻", "なし"):
        rr = [r for r in rows if r["間隔"] == g and r["条件"] == cond]
        e[cond] = {lab + k: stat([r[lab][k] for r in rr]) for lab in ("t0", "t1", "tu") for k in ("支持", "反証")}
        e[cond]["喪失"] = sum(r["喪失"] for r in rr)
    a = e["別刻"]["t0反証"]; b = e["同刻"]["t0反証"]; e["t0 の反証: 同刻の最小 − 別刻の最大"] = round(b["最小"] - a["最大"], 3)
    a = e["別刻"]["t1支持"]; b = e["同刻"]["t1支持"]; e["t1 の支持: 別刻の最小と最大／同刻"] = [a["最小"], a["最大"], b["平均"]]
    summ["間隔 %d" % g] = e
obs = [r[lab][k] for r in rows for lab in ("t0", "t1", "tu") for k in ("支持", "反証")]; ex = [r[lab]["近さからの見込み"][k] for r in rows for lab in ("t0", "t1", "tu") for k in ("支持", "反証")]
dv = np.abs(np.array(obs) - np.array(ex)); summ["得点と近さ"] = dict(読みの数=len(obs), 相関=round(float(np.corrcoef(obs, ex)[0, 1]), 4), ずれの平均=round(float(dv.mean()), 4), ずれの最大=round(float(dv.max()), 4), ずれが025を越えた数=int((dv > 0.25).sum()))
print(json.dumps(summ, ensure_ascii=False))
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 組=QUADS, t0=T0, 間隔=list(GAPS), 素数=PS), まとめ=summ, 行=rows), open("/mnt/project-files/kotoyui_results/order77/result.json", "w"), ensure_ascii=False, indent=1)
