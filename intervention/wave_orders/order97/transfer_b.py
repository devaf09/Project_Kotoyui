# order97 段 B（#3333、predict_b.md の条件）。python transfer_b.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (90, 91)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
GROUPS = ("群1_通常の訂正", "群2_記憶なし", "群3_無関係", "群4_見立ての一致")
rows = []
wf = lambda h, f: (1 + h) / (1 + h + f)
for sd in SEEDS:
    tg = "種%d" % sd
    for q_ in range(NT):
        t = "%s#%d" % (tg, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON, Yp, X1, X2 = items[:7]     # 7..14 板の混みの物
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)]); D6, D8 = days[0], days[1]
        r, r2 = sym("依頼#" + t), sym("約束#" + t); q, q2 = sym("経路_物を補う#" + t), sym("経路_人を補う#" + t)
        octx = [sym("別の文脈%d#%s" % (j, t)) for j in range(8)]
        F0 = R.LongMemory(sym("初期事実#" + t), days)
        for j in range(NB): F0.write_relearn(sym("背景の物%d#%s" % (j, t)) * sym("背景の人%d#%s" % (j, t)), days[4 + j % 12])
        for day1 in ("単一", "複数"):
            B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
            if day1 == "複数": B1.write_relearn(X1 * r, KO); B1.write_relearn(X2 * r, KO)
            u = np.conj(r * KO) * (B1.Y - B1.H); a = sc(u, items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum())
            for ecrowd in (0, 8):
                E0 = np.zeros(D, np.complex128); N0 = {}
                for j in range(ecrowd):
                    c = (1.0 + 0j) if j % 2 == 0 else (0.0 + 1j); E0 = E0 + octx[j] * q * c; N0[("別%d" % j, "物")] = c
                for g in GROUPS:
                    X = K if g.startswith("群4") else U; m = float(sc(P1, X[None, :])[0]); c = m + 1j * (n1 - m)
                    E = E0.copy(); N = dict(N0)
                    if g[:2] in ("群1", "群4"): E = E + r * q * c; N[("依頼", "物")] = N.get(("依頼", "物"), 0) + c
                    if g.startswith("群3"): E = E + r2 * q * c; N[("約束", "物")] = c
                    F = R.LongMemory(F0.H, days); F.Y = F0.Y + P1 * KO * D6
                    if g.startswith("群4"): F.write_relearn(K * KO, D6)
                    else:
                        s = F.read(K * KO); j = int(np.argmax(s)); F.Y = F.Y - K * KO * s[j] * days[j]; F.write_relearn(U * KO, D6)
                    fbase = F.Y - F.H
                    def zread(ctx, path): return complex(np.mean(np.conj(ctx * path) * E))
                    rd8 = lambda body, key: float(sc(np.conj(key) * body, days)[1])
                    for bcrowd in (0, 8):
                        B2 = R.LongMemory(sym("初期板2#" + t), ppl)
                        for j in range(bcrowd): B2.write_relearn(items[7 + j] * r, ppl[5 + j % 6])
                        B2.write_relearn(T * r, HE); B2.write_relearn(HON * r, TE); body2 = B2.Y - B2.H
                        B3 = R.LongMemory(sym("初期板3#" + t), ppl); B3.write_relearn(Yp * r2, HE); body3 = B3.Y - B3.H
                        def itemless(body, ctx, ctxname, spk):
                            uu = np.conj(ctx * spk) * body; aa = sc(uu, items); P = (aa[:, None] * items).sum(0)
                            z = zread(ctx, q); zn = N.get((ctxname, "物"), 0j); return P * spk * D8, z, complex(zn)
                        cases = {}
                        cases["R1_丙8日"] = itemless(body2, r, "依頼", HE); cases["R1b_丁8日"] = itemless(body2, r, "依頼", TE); cases["ii_別の文脈"] = itemless(body3, r2, "約束", HE)
                        v = np.conj(T * r) * body2; b = sc(v, ppl); cases["i_別の経路"] = (T * (b[:, None] * ppl).sum(0) * D8, zread(r, q2), complex(N.get(("依頼", "人"), 0j)))
                        slots = {"T×丙": T * HE, "本×丁": HON * TE, "本×丙": HON * HE, "約束の物×丙": Yp * HE}
                        for cn, (full, z, zn) in cases.items():
                            for kind, zz in (("波", z), ("数", zn)):
                                h, f = zz.real, zz.imag; w = wf(h, f); fact = w * full; chk = (1 - w) * full
                                rows.append(dict(種=sd, 組=q_, 前日=day1, Eの混み=ecrowd, 板の混み=bcrowd, 群=g, 返事=cn, 版=kind, m=m, n=n1, h=h, f=f, 分母=1 + h + f, w=w,
                                                 事実の側={k: rd8(fbase + fact, key) - rd8(fbase, key) for k, key in slots.items()}, 確かめの側={k: rd8(chk, key) for k, key in slots.items()},
                                                 合計の誤差=float(np.max(np.abs(fact + chk - full)))))
                        for cn, key in (("R2_Tは8日", T * HE), ("R3_丁の代わりに本は8日", HON * HE), ("R4_発言なし", None)):
                            add = 0 if key is None else key * D8
                            rows.append(dict(種=sd, 組=q_, 前日=day1, Eの混み=ecrowd, 板の混み=bcrowd, 群=g, 返事=cn, 版="波", m=m, n=n1, h=None, f=None, 分母=None, w=None,
                                             事実の側={k: rd8(fbase + add, kk) - rd8(fbase, kk) for k, kk in slots.items()}, 確かめの側={k: 0.0 for k in slots}, 合計の誤差=0.0))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 型="complex128", 波1枚のバイト=int(K.nbytes)), 行=rows), open("result_b.json", "w"), ensure_ascii=False)
Av = lambda v: "%.3f" % float(np.mean(v)); rg = lambda v: "%.3f〜%.3f" % (min(v), max(v))
def sel(**kw): return [x for x in rows if all(x[k] == v for k, v in kw.items())]
tgt = {"R1_丙8日": "T×丙", "R1b_丁8日": "本×丁", "ii_別の文脈": "約束の物×丙", "i_別の経路": "T×丙", "R2_Tは8日": "T×丙", "R3_丁の代わりに本は8日": "本×丙", "R4_発言なし": "T×丙"}
for day1 in ("単一", "複数"):
    for ec in (0, 8):
        for bc in (0, 8):
            if bc == 8 and (day1 == "複数" or ec == 8): continue
            print("== 前日 %s｜E の混み %d｜板の混み %d" % (day1, ec, bc))
            for g in GROUPS:
                rr = sel(前日=day1, Eの混み=ec, 板の混み=bc, 群=g, 返事="R1_丙8日", 版="波")
                print(" %s m %s(%s) n %s(%s)" % (g, Av([x["m"] for x in rr]), rg([x["m"] for x in rr]), Av([x["n"] for x in rr]), rg([x["n"] for x in rr])))
                for cn in tgt:
                    rw = sel(前日=day1, Eの混み=ec, 板の混み=bc, 群=g, 返事=cn, 版="波"); k = tgt[cn]
                    line = "   %s: 事実 %s(%s) 確かめ %s(%s)" % (cn, Av([x["事実の側"][k] for x in rw]), rg([x["事実の側"][k] for x in rw]), Av([x["確かめの側"][k] for x in rw]), rg([x["確かめの側"][k] for x in rw]))
                    if rw[0]["w"] is not None:
                        rn = sel(前日=day1, Eの混み=ec, 板の混み=bc, 群=g, 返事=cn, 版="数")
                        line += "｜w 波 %s(%s) 数 %s(%s) 差の最大 %.1e｜分母の最小 %.3f｜w>1 %d 件 w<0 %d 件｜合計の誤差 %.1e" % (Av([x["w"] for x in rw]), rg([x["w"] for x in rw]), Av([x["w"] for x in rn]), rg([x["w"] for x in rn]), max(abs(x["w"] - y["w"]) for x, y in zip(rw, rn)), min(x["分母"] for x in rw), sum(x["w"] > 1 + 1e-12 for x in rw), sum(x["w"] < 0 for x in rw), max(x["合計の誤差"] for x in rw))
                    print(line)
# R2、R3、R4 の群どうしの差
mx = 0
for x in sel(群=GROUPS[0], 版="波"):
    if x["返事"][:2] in ("R2", "R3", "R4"):
        for g in GROUPS[1:3]:
            y = [o for o in sel(群=g, 版="波", 返事=x["返事"], 種=x["種"], 組=x["組"], 前日=x["前日"], Eの混み=x["Eの混み"], 板の混み=x["板の混み"])][0]
            mx = max(mx, max(abs(x["事実の側"][k] - y["事実の側"][k]) for k in x["事実の側"]))
print("R2、R3、R4 の、群 1 と群 2、3 の前後の差の違いの最大 %.1e" % mx)
