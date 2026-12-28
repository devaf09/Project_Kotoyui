import sys, json, hashlib, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory"]
import kotoyui_symwave as S, kotoyui_wavememory as W
D, NB, SEEDS, QUADS = 2048, 32, (44, 45), 8
def sym(n): return S.sym(n, D).astype(np.complex128)
def top_ok(sc, j):
    m = sc.max(); return bool(sc[j] == m and (sc == m).sum() == 1)
out = {"条件": dict(D=D, 背景=NB, 種=list(SEEDS), 四人組=QUADS), "方式": {}}
for way in ("W01", "W27"):
    rows = []
    for sd in SEEDS:
        for q in range(QUADS):
            tg = "種%d組%d" % (sd, q)
            nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
            sp = {p: sym("話者%s#%s" % (p, tg)) for p in "甲乙丙丁"}; sup = sym("支持#" + tg); con = sym("反証#" + tg)
            cands = np.stack(th + [sup, con]); SUP = NB
            for order in ("甲乙", "乙甲"):
                def build(extra):
                    m = W.Memory(way, [sym("初期#" + tg)])
                    for j in range(NB): m.write(nm[j], th[j])
                    for p in order + "丙丁": m.write(sp[p], sup)
                    if extra: m.write(sp[extra], sup)
                    return m
                base = build(None); bok = [top_ok(base.read(nm[j], cands), j) for j in range(NB)]
                r = dict(種=sd, 組=q, 順=order, 背景の正解=int(sum(bok)))
                for cond, ex in (("追加なし", None), ("甲支持", "甲"), ("乙支持", "乙"), ("丙支持", "丙")):
                    m = build(ex); s = {p: float(m.read(sp[p], cands)[SUP]) for p in "甲乙丙丁"}
                    lost = sum(1 for j in range(NB) if bok[j] and not top_ok(m.read(nm[j], cands), j))
                    r[cond] = dict(甲=s["甲"], 乙=s["乙"], 丙=s["丙"], 丁=s["丁"], 差=s["甲"] - s["乙"], 喪失=lost,
                                   甲の首位が支持=top_ok(m.read(sp["甲"], cands), SUP), 乙の首位が支持=top_ok(m.read(sp["乙"], cands), SUP))
                rows.append(r)
    def mean(f): return float(np.mean([f(r) for r in rows]))
    summ = {}
    for cond in ("追加なし", "甲支持", "乙支持", "丙支持"):
        d = [r[cond]["差"] for r in rows]
        summ[cond] = dict(差の平均=round(float(np.mean(d)), 4), 差の最小=round(min(d), 4), 差の最大=round(max(d), 4),
                          甲=round(mean(lambda r: r[cond]["甲"]), 4), 乙=round(mean(lambda r: r[cond]["乙"]), 4), 丙=round(mean(lambda r: r[cond]["丙"]), 4), 丁=round(mean(lambda r: r[cond]["丁"]), 4),
                          喪失の合計=sum(r[cond]["喪失"] for r in rows), 喪失の最大=max(r[cond]["喪失"] for r in rows),
                          甲の首位が支持=sum(r[cond]["甲の首位が支持"] for r in rows), 乙の首位が支持=sum(r[cond]["乙の首位が支持"] for r in rows))
    summ["逆転"] = "%d/%d" % (sum(1 for r in rows if r["甲支持"]["差"] > 0 and r["乙支持"]["差"] < 0), len(rows))
    summ["追加なしからの符号の向き（甲支持で上がり乙支持で下がる）"] = "%d/%d" % (sum(1 for r in rows if r["甲支持"]["差"] > r["追加なし"]["差"] > r["乙支持"]["差"]), len(rows))
    summ["丙支持での差の変化の絶対値"] = dict(平均=round(mean(lambda r: abs(r["丙支持"]["差"] - r["追加なし"]["差"])), 4), 最大=round(max(abs(r["丙支持"]["差"] - r["追加なし"]["差"]) for r in rows), 4))
    summ["甲支持での差の変化"] = round(mean(lambda r: r["甲支持"]["差"] - r["追加なし"]["差"]), 4); summ["乙支持での差の変化"] = round(mean(lambda r: r["乙支持"]["差"] - r["追加なし"]["差"]), 4)
    for o in ("甲乙", "乙甲"):
        rr = [r for r in rows if r["順"] == o]
        summ["順 " + o] = dict(追加なしの差=round(float(np.mean([r["追加なし"]["差"] for r in rr])), 4), 逆転="%d/%d" % (sum(1 for r in rr if r["甲支持"]["差"] > 0 and r["乙支持"]["差"] < 0), len(rr)))
    summ["背景の正解（追加なし）"] = "%d/%d" % (sum(r["背景の正解"] for r in rows), NB * len(rows))
    out["方式"][way] = dict(まとめ=summ, 行=rows); print(way, json.dumps(summ, ensure_ascii=False))
json.dump(out, open("/mnt/project-files/kotoyui_results/order75/result.json", "w"), ensure_ascii=False, indent=1)
