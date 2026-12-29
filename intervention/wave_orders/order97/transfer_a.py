# order97 段 A（#3325、predict.md の条件）。python transfer_a.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (88, 89)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
GROUPS = ("群1_記憶あり", "群2_記憶なし", "群3_同量の別件"); CROWDS = ("無し", "無関係8件"); REPLIES = ("R1_物の語なし", "R2_Tは8日", "R3_丁の代わりに本は8日", "R4_発言なし")
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    for q in range(NT):
        t = "%s#%d" % (tg, q)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON, Z1, Z2 = items[:6]       # 6..13 混みの物
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE, P1 = ppl[:5]              # 5..10 ほかの人
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)]); D6, D8, DA, DB = days[0], days[1], days[2], days[3]
        REQ = sym("依頼#" + t)
        F = R.LongMemory(sym("初期事実#" + t), days)
        for j in range(NB): F.write_relearn(sym("背景の物%d#%s" % (j, t)) * sym("背景の人%d#%s" % (j, t)), days[4 + j % 12])
        F.write_relearn(Z1 * P1, DA)                                                    # 群 3 が引く、無関係な前からの事実
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * REQ, KO); B1.write_relearn(U * REQ, OT)
        u = np.conj(REQ * KO) * (B1.Y - B1.H); s1 = sc(u, items); F.Y = F.Y + (s1[:, None] * items).sum(0) * KO * D6     # 甲「6 日」を投影で書く
        split = F.Y.copy()
        def relearn_sub(M, key):
            s = M.read(key); j = int(np.argmax(s)); M.Y = M.Y - key * s[j] * days[j]; return float(s[j])
        state = {}
        for g in GROUPS:
            G = R.LongMemory(F.H, days); G.Y = split.copy()
            if g.startswith("群1"): relearn_sub(G, K * KO); G.write_relearn(U * KO, D6)
            if g.startswith("群3"): relearn_sub(G, Z1 * P1); G.write_relearn(Z2 * P1, DB)
            state[g] = G
        back = {g: dict(傘x甲の6日=float(state[g].read(U * KO)[0]), Kx甲の6日=float(state[g].read(K * KO)[0]), 別件の読み=float(state[g].read(Z2 * P1)[3]), 波の大きさ=state[g].size()) for g in GROUPS}
        slots = {"T×丙": T * HE, "本×丙": HON * HE, "本×丁": HON * TE, "T×丁": T * TE}
        for crowd in CROWDS:
            B2 = R.LongMemory(sym("初期板2#" + t), ppl)
            if crowd != "無し":
                for j in range(8): B2.write_relearn(items[6 + j] * REQ, ppl[5 + j % 6])
            B2.write_relearn(T * REQ, HE); B2.write_relearn(HON * REQ, TE)
            u2 = np.conj(REQ * HE) * (B2.Y - B2.H); r1 = sc(u2, items); proj = (r1[:, None] * items).sum(0) * HE
            for g in GROUPS:
                G0 = state[g]; pre = {n: (float(G0.read(k)[1]), float(G0.read(k)[0])) for n, k in slots.items()}
                for rep in REPLIES:
                    for style in ("足すだけ", "首位を引いて足す"):
                        if style != "足すだけ" and rep[:2] not in ("R2", "R3"): continue
                        G = R.LongMemory(G0.H, days); G.Y = G0.Y.copy()
                        if rep.startswith("R1"): G.Y = G.Y + proj * D8
                        elif rep.startswith("R2"):
                            if style == "足すだけ": G.Y = G.Y + T * HE * D8
                            else: G.write_relearn(T * HE, D8)
                        elif rep.startswith("R3"):
                            if style == "足すだけ": G.Y = G.Y + HON * HE * D8
                            else: G.write_relearn(HON * HE, D8)
                        post = {n: (float(G.read(k)[1]), float(G.read(k)[0])) for n, k in slots.items()}
                        rows.append(dict(種=sd, 組=q, 群=g, 混み=crowd, 返事=rep, 書き方=style, 読み1_T=float(r1[2]), 読み1_本=float(r1[3]), 前日の読み戻し=back[g],
                                         直前_8日={n: pre[n][0] for n in slots}, 直後_8日={n: post[n][0] for n in slots}, 差_8日={n: post[n][0] - pre[n][0] for n in slots},
                                         直前_6日={n: pre[n][1] for n in slots}, 直後_6日={n: post[n][1] for n in slots}))
        assert np.array_equal(split, F.Y)
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 組=NT, 型="complex128", 波1枚のバイト=int(K.nbytes)), 行=rows), open("result.json", "w"), ensure_ascii=False)
Av = lambda v: "%.3f" % float(np.mean(v)); rg = lambda v: "%.3f〜%.3f" % (min(v), max(v))
key = lambda r: (r["種"], r["組"], r["混み"], r["返事"], r["書き方"])
by = {}
for r in rows: by.setdefault(r["群"], {})[key(r)] = r
print("前日の読み戻し")
for g in GROUPS:
    rr = [r for r in rows if r["群"] == g and r["混み"] == "無し" and r["返事"].startswith("R4")]
    print(" ", g, " ".join("%s %s(%s)" % (n, Av([r["前日の読み戻し"][n] for r in rr]), rg([r["前日の読み戻し"][n] for r in rr])) for n in ("傘x甲の6日", "Kx甲の6日", "別件の読み", "波の大きさ")))
for crowd in CROWDS:
    for rep in REPLIES:
        for style in ("足すだけ", "首位を引いて足す"):
            ks = [k for k in by[GROUPS[0]] if k[2] == crowd and k[3] == rep and k[4] == style]
            if not ks: continue
            print("%s｜%s｜%s 読み1 T %s 本 %s 群の差(読み1) %.1e" % (crowd, rep, style, rg([by[GROUPS[0]][k]["読み1_T"] for k in ks]), rg([by[GROUPS[0]][k]["読み1_本"] for k in ks]), max(abs(by[GROUPS[0]][k]["読み1_T"] - by[g][k]["読み1_T"]) for k in ks for g in GROUPS)))
            for n in ("T×丙", "本×丙", "本×丁", "T×丁"):
                line = "   %s:" % n
                for g in GROUPS: line += " %s 直前8 %s 差8 %s(%s) 直後6 %s｜" % (g[:2], rg([by[g][k]["直前_8日"][n] for k in ks]), Av([by[g][k]["差_8日"][n] for k in ks]), rg([by[g][k]["差_8日"][n] for k in ks]), rg([by[g][k]["直後_6日"][n] for k in ks]))
                for a, b in ((0, 1), (2, 1)):
                    dd = [by[GROUPS[a]][k]["差_8日"][n] - by[GROUPS[b]][k]["差_8日"][n] for k in ks]; da = [by[GROUPS[a]][k]["直後_8日"][n] - by[GROUPS[b]][k]["直後_8日"][n] for k in ks]; d6 = [by[GROUPS[a]][k]["直後_6日"][n] - by[GROUPS[b]][k]["直後_6日"][n] for k in ks]
                    line += " [群%d−群2] 差8 の差 最大 %.1e 直後8 の差 %s(%s) 直後6 の差 %s(%s)" % (a + 1, max(abs(x) for x in dd), Av(da), rg(da), Av(d6), rg(d6))
                print(line)
