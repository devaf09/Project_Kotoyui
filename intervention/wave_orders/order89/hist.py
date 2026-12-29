# order89（#3190、predict.md の条件）。python hist.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn", "_candidate_evidence"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R, kotoyui_evidence as E
D, NB, NT, SEEDS = 2048, 32, 16, (72, 73)
sym = lambda n: S.sym(n, D).astype(np.complex128)
XI, YI = NB, NB + 1
HIST = {"H1": ((4, 1), (1, 4)), "H2_交換": ((1, 4), (4, 1)), "H3_同数_正味0": ((2, 2), (2, 2)), "H4_同数_正味3": ((4, 1), (4, 1))}
rows = []
for sd in SEEDS:
    tg = "種%d" % sd; rng = np.random.default_rng(sd)
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
    ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]; others = [sym("ほかの話者%d#%s" % (j, tg)) for j in range(8)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); X = sym("X%d#%s" % (q, tg)); Y = sym("Y%d#%s" % (q, tg)); P = sym("話者P%d#%s" % (q, tg)); Q = sym("話者Q%d#%s" % (q, tg))
        cands = np.stack(th + [X, Y] + ut)
        L = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
        for j in range(NB): L.write_relearn(nm[j], th[j])
        bok = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
        L.write_relearn(k*P, X); L.write_relearn(k*Q, Y)
        sP, sQ = L.read(k*P), L.read(k*Q)
        now = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
        lab = lambda s: "X" if int(np.argmax(s)) == XI else ("Y" if int(np.argmax(s)) == YI else "その他")
        oh = [(int(rng.integers(0, 5)), int(rng.integers(0, 5))) for _ in others]
        base = sP + sQ
        rows.append(dict(種=sd, 対象=q, 場面="基準_履歴なしの和", X=float(base[XI]), Y=float(base[YI]), 首位=lab(base), 喪失=sum(1 for i in range(NB) if bok[i] and not now[i]), 背景の元の正解=sum(bok)))
        for hname, (hp, hq) in HIST.items():
            ev = E.Evidence(sym("証拠の初期#%s#%d#%s" % (tg, q, hname)), sym("支持#%s" % tg), sym("反証#%s" % tg))
            seq = [(P, "支持")]*hp[0] + [(P, "反証")]*hp[1] + [(Q, "支持")]*hq[0] + [(Q, "反証")]*hq[1]
            for o, (a, b) in zip(others, oh): seq += [(o, "支持")]*a + [(o, "反証")]*b
            for i in rng.permutation(len(seq)): ev.add(seq[i][0], seq[i][1])
            nP, nQ = ev.read(P)["正味"], ev.read(Q)["正味"]
            tot = nP*sP + nQ*sQ
            rows.append(dict(種=sd, 対象=q, 場面=hname, X=float(tot[XI]), Y=float(tot[YI]), 首位=lab(tot), ほかの最大=float(np.max(np.delete(tot, [XI, YI]))), 正味P=nP, 正味Q=nQ, 正味の誤差P=nP-(hp[0]-hp[1]), 正味の誤差Q=nQ-(hq[0]-hq[1]),
                             履歴の書き込みの数=len(seq)))
A = lambda v: round(float(np.mean(v)), 3)
summ = {}
for name in ["基準_履歴なしの和"] + list(HIST):
    rr = [r for r in rows if r["場面"] == name]; d = [r["X"] - r["Y"] for r in rr]
    e = dict(分母=len(rr), X=A([r["X"] for r in rr]), Y=A([r["Y"] for r in rr]), X引くYの幅=[round(min(d), 3), round(max(d), 3)], 首位={x: sum(1 for r in rr if r["首位"] == x) for x in ("X", "Y", "その他")})
    if name != "基準_履歴なしの和":
        e.update(正味P=A([r["正味P"] for r in rr]), 正味Q=A([r["正味Q"] for r in rr]), 正味の誤差の最大=round(max(max(abs(r["正味の誤差P"]), abs(r["正味の誤差Q"])) for r in rr), 3), ほかの最大=round(max(r["ほかの最大"] for r in rr), 3),
                 履歴の書き込みの数=[min(r["履歴の書き込みの数"] for r in rr), max(r["履歴の書き込みの数"] for r in rr)])
    else: e["喪失"] = "%d/%d" % (sum(r["喪失"] for r in rr), sum(r["背景の元の正解"] for r in rr))
    summ[name] = e; print(name, e)
h1 = summ["H1"]["首位"]; summ["H5_今回だけ履歴に反する"] = dict(分母=32, 波="H1 と同じ", 望み="Y", 正解=h1["Y"], 誤り=h1["X"] + h1["その他"]); print("H5", summ["H5_今回だけ履歴に反する"])
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=50, 履歴=HIST, 合計の式="正味(P)×得点_P + 正味(Q)×得点_Q（波の外。提案の形の試算）"), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
