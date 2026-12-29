# order87（#3140、predict.md の条件）。python repeat.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_clock as C, kotoyui_wavememory as W, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (68, 69)
PS = C.primes(15); sym = lambda n: S.sym(n, D).astype(np.complex128)
clk = lambda t: C.clock(t, PS, D).astype(np.complex128)
OLD, NEW = NB, NB + 1
def run():
    rows = []
    for sd in SEEDS:
        tg = "種%d" % sd
        nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
        ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]; sp = [sym("発信元%d#%s" % (j, tg)) for j in range(9)]
        for q in range(NT):
            k = sym("対象名%d#%s" % (q, tg)); old = sym("旧%d#%s" % (q, tg)); new = sym("新%d#%s" % (q, tg))
            cands = np.stack(th + [old, new] + ut)
            forms = {"①名だけ": dict(繰り返し=[k]*8, 独立=[k]*8, 訂正={"同じ問い": k}, 全部=[k]),
                     "②発信元": dict(繰り返し=[k*sp[0]]*8, 独立=[k*sp[i] for i in range(8)], 訂正={"あ_新しい発信元": k*sp[8], "い_同じ発信元s0": k*sp[0]}, 全部=[k*sp[i] for i in range(9)]),
                     "③時点": dict(繰り返し=[k*clk(5)]*8, 独立=[k*clk(5*(i+1)) for i in range(8)], 訂正={"あ_新しい時点45": k*clk(45), "い_同じ時点5": k*clk(5)}, 全部=[k*clk(5*(i+1)) for i in range(9)])}
            for fname, f in forms.items():
                for stream in ("繰り返し", "独立"):
                    for cname, ck in f["訂正"].items():
                        for mem in ("足すだけ", "ウ", "短期だけ", "併用"):
                            L = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
                            for j in range(NB): L.write_relearn(nm[j], th[j])
                            bok = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
                            Sm = W.Memory("W27", [sym("初期位#%s#%d" % (tg, q))])
                            def write(key, val, vi):
                                if mem == "足すだけ": L.write_plain(key, val)
                                elif mem == "ウ": L.write_relearn(key, val)
                                elif mem == "短期だけ": Sm.write(key, val)
                                else: Sm.write(key, val); R.transfer(Sm, L, key, weighted=True)
                            rd = lambda key: (R.short_read(Sm, key, cands) if mem == "短期だけ" else L.read(key))
                            for key in f[stream]: write(key, old, OLD)
                            def snap():
                                a = rd(ck); b = sum(rd(x) for x in f["全部"]); n = rd(k)
                                lab = lambda s: "新" if int(np.argmax(s)) == NEW else ("旧" if int(np.argmax(s)) == OLD else "その他")
                                return dict(a_旧=float(a[OLD]), a_新=float(a[NEW]), a_首位=lab(a), b_旧=float(b[OLD]), b_新=float(b[NEW]), b_首位=lab(b), b_ほかの最大=float(np.max(np.delete(b, [OLD, NEW]))),
                                            名だけ_旧=float(n[OLD]), 名だけ_新=float(n[NEW]))
                            before = snap(); wave_before = (L.Y.copy(), Sm.Y[0].copy())
                            write(ck, new, NEW); after = snap()
                            now = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
                            rows.append(dict(種=sd, 対象=q, 問い=fname, 流れ=stream, 訂正=cname, 記憶=mem, 前=before, 後=after, 喪失=sum(1 for i in range(NB) if bok[i] and not now[i]), 背景の元の正解=sum(bok),
                                             _w=wave_before))
    return rows
rows = run()
# ①の識別不能の対照: 繰り返しと独立で、訂正の前の波の差
idx = {(r["種"], r["対象"], r["問い"], r["流れ"], r["訂正"], r["記憶"]): r for r in rows}
diff = {}
for (sd, q, fn, st, cn, me), r in idx.items():
    if st != "繰り返し": continue
    o = idx[(sd, q, fn, "独立", cn, me)]
    d = max(float(np.max(np.abs(r["_w"][0] - o["_w"][0]))), float(np.max(np.abs(r["_w"][1] - o["_w"][1]))))
    diff.setdefault(fn + " " + me, []).append(d)
for r in rows: del r["_w"]
A = lambda v: round(float(np.mean(v)), 3)
summ = {"訂正の前の波の差の最大（繰り返し 対 独立）": {k_: round(max(v), 6) for k_, v in diff.items()}}
for fn in ("①名だけ", "②発信元", "③時点"):
    for cn in sorted({r["訂正"] for r in rows if r["問い"] == fn}):
        for me in ("足すだけ", "ウ", "短期だけ", "併用"):
            for st in ("繰り返し", "独立"):
                rr = [r for r in rows if r["問い"] == fn and r["訂正"] == cn and r["記憶"] == me and r["流れ"] == st]
                e = dict(分母=len(rr), 前_b_旧=A([r["前"]["b_旧"] for r in rr]), 前_b_旧の幅=[round(min(r["前"]["b_旧"] for r in rr), 3), round(max(r["前"]["b_旧"] for r in rr), 3)],
                         後_b_旧=A([r["後"]["b_旧"] for r in rr]), 後_b_新=A([r["後"]["b_新"] for r in rr]), 後_b_新引く旧の幅=[round(min(r["後"]["b_新"]-r["後"]["b_旧"] for r in rr), 3), round(max(r["後"]["b_新"]-r["後"]["b_旧"] for r in rr), 3)],
                         後_b_首位={x: sum(1 for r in rr if r["後"]["b_首位"] == x) for x in ("新", "旧", "その他")}, 後_b_ほかの最大=round(max(r["後"]["b_ほかの最大"] for r in rr), 3),
                         後_a_旧=A([r["後"]["a_旧"] for r in rr]), 後_a_新=A([r["後"]["a_新"] for r in rr]), 後_a_首位={x: sum(1 for r in rr if r["後"]["a_首位"] == x) for x in ("新", "旧", "その他")},
                         後_名だけ_旧=A([r["後"]["名だけ_旧"] for r in rr]), 後_名だけ_新=A([r["後"]["名だけ_新"] for r in rr]),
                         喪失="%d/%d" % (sum(r["喪失"] for r in rr), sum(r["背景の元の正解"] for r in rr)))
                name = "%s｜%s｜%s｜%s" % (fn, cn, me, st); summ[name] = e
                print(name, "前b旧%.2f%s 後b旧%.2f新%.2f 差幅%s 首位%s | a旧%.2f新%.2f%s | 名だけ旧%.2f新%.2f | 喪失%s" % (e["前_b_旧"], e["前_b_旧の幅"], e["後_b_旧"], e["後_b_新"], e["後_b_新引く旧の幅"], e["後_b_首位"], e["後_a_旧"], e["後_a_新"], e["後_a_首位"], e["後_名だけ_旧"], e["後_名だけ_新"], e["喪失"]))
print(summ["訂正の前の波の差の最大（繰り返し 対 独立）"])
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=50), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
