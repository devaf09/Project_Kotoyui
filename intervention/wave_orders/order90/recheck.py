# order90（#3199、predict.md の条件）。python recheck.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_clock as C, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (74, 75)
PS = C.primes(15); sym = lambda n: S.sym(n, D).astype(np.complex128); clk = lambda t: C.clock(t, PS, D).astype(np.complex128)
XI, YI = NB, NB + 1
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); X = sym("X%d#%s" % (q, tg)); Y = sym("Y%d#%s" % (q, tg))
        P, Q, Rr = (sym("話者%s%d#%s" % (n, q, tg)) for n in "PQR")
        cands = np.stack(th + [X, Y] + ut)
        A = dict(base=[(k*P, XI), (k*Q, YI)], keys=[k*P, k*Q, k*Rr],
                 conds={"返答なし": [], "撤回P": [(k*P, YI)], "撤回Q": [(k*Q, XI)], "維持P": [(k*P, XI)], "維持Q": [(k*Q, YI)], "第三者R": [(k*Rr, YI)]})
        B = dict(base=[(k*P*clk(5), XI), (k*Q*clk(10), YI)], keys=[k*P*clk(5), k*Q*clk(10), k*P*clk(20)],
                 conds={"返答なし": [], "維持P_時点20": [(k*P*clk(20), XI)], "反復P_時点20": [(k*P*clk(20), XI)], "撤回P_時点20": [(k*P*clk(20), YI)], "維持P_同じ時点5": [(k*P*clk(5), XI)]})
        for fname, f in (("A", A), ("B", B)):
            waves = {}
            for cname, extra in f["conds"].items():
                L = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
                for j in range(NB): L.write_relearn(nm[j], th[j])
                bok = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
                for key, vi in f["base"] + extra: L.write_relearn(key, cands[vi])
                waves[cname] = L.Y.copy()
                s = sum(L.read(x) for x in f["keys"]); per = [L.read(x) for x in f["keys"]]
                lab = "X" if int(np.argmax(s)) == XI else ("Y" if int(np.argmax(s)) == YI else "その他")
                now = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
                rows.append(dict(種=sd, 対象=q, 形=fname, 条件=cname, X=float(s[XI]), Y=float(s[YI]), 首位=lab, ほかの最大=float(np.max(np.delete(s, [XI, YI]))),
                                 問いごとのX=[float(p[XI]) for p in per], 問いごとのY=[float(p[YI]) for p in per], 喪失=sum(1 for i in range(NB) if bok[i] and not now[i]), 背景の元の正解=sum(bok)))
            for cname in f["conds"]:
                d = waves[cname] - waves["返答なし"]
                rows[-len(f["conds"]) + list(f["conds"]).index(cname)]["返答なしとの波の差"] = dict(最大=float(np.max(np.abs(d))), 二乗の平均=float(np.mean(np.abs(d)**2)))
            if fname == "B": rows[-1]["_"] = 0; rows[-3]["維持との波の差の最大"] = float(np.max(np.abs(waves["反復P_時点20"] - waves["維持P_時点20"])))
Av = lambda v: round(float(np.mean(v)), 3)
summ = {}
for fname in ("A", "B"):
    base = {(r["種"], r["対象"]): r for r in rows if r["形"] == fname and r["条件"] == "返答なし"}
    for cname in dict.fromkeys(r["条件"] for r in rows if r["形"] == fname):
        rr = [r for r in rows if r["形"] == fname and r["条件"] == cname]; d = [r["X"] - r["Y"] for r in rr]
        e = dict(分母=len(rr), X=Av([r["X"] for r in rr]), Y=Av([r["Y"] for r in rr]), X引くYの幅=[round(min(d), 3), round(max(d), 3)], 首位={x: sum(1 for r in rr if r["首位"] == x) for x in ("X", "Y", "その他")},
                 返答なしと首位が同じ=sum(1 for r in rr if r["首位"] == base[(r["種"], r["対象"])]["首位"]),
                 返答なしとの得点の差の最大=round(max(max(abs(r["X"] - base[(r["種"], r["対象"])]["X"]), abs(r["Y"] - base[(r["種"], r["対象"])]["Y"])) for r in rr), 3),
                 返答なしとの波の差_成分の最大=round(max(r["返答なしとの波の差"]["最大"] for r in rr), 4), 返答なしとの波の差_二乗の平均=round(float(np.mean([r["返答なしとの波の差"]["二乗の平均"] for r in rr])), 5),
                 問いごとのX=[Av([r["問いごとのX"][i] for r in rr]) for i in range(3)], 問いごとのY=[Av([r["問いごとのY"][i] for r in rr]) for i in range(3)],
                 喪失="%d/%d" % (sum(r["喪失"] for r in rr), sum(r["背景の元の正解"] for r in rr)))
        if cname == "反復P_時点20": e["維持との波の差の最大"] = max(r.get("維持との波の差の最大", 0.0) for r in rr)
        summ[fname + "｜" + cname] = e; print(fname, cname, e)
for r in rows: r.pop("_", None)
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=50), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
