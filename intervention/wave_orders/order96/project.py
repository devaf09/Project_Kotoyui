# order96（#3316、predict.md の条件）。python project.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (86, 87)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
CROWDS = ("無し", "無関係8件", "甲への別件2件を含む8件"); ARR = ("基本", "組の交換"); NC = (18, 66)
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    for q in range(NT):
        t = "%s#%d" % (tg, q)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(66)]); K, U = items[0], items[1]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(9)]); KO, OT, HE = ppl[0], ppl[1], ppl[2]
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)]); D6, D7, D9 = days[0], days[1], days[2]
        REQ = sym("依頼#" + t)
        F = R.LongMemory(sym("初期事実#" + t), days)
        for j in range(NB): F.write_relearn(sym("背景の物%d#%s" % (j, t)) * sym("背景の人%d#%s" % (j, t)), days[3 + j % 13])
        for arr in ARR:
            pK, pU = (OT, KO) if arr == "組の交換" else (KO, OT)
            Fa = R.LongMemory(F.H, days); Fa.Y = F.Y.copy()
            Fa.write_relearn(K * pK, D7); Fa.write_relearn(U * pU, D9)
            for key in (K * pK, U * pU):
                s = Fa.read(key); j = int(np.argmax(s)); Fa.Y = Fa.Y - key * s[j] * days[j]
            for j in range(3): Fa.write_relearn(items[10 + j] * HE, days[3 + j])
            f9 = Fa.Y.copy(); base = Fa.Y - Fa.H
            rd = lambda body, key: float(sc(np.conj(key) * body, days)[0])
            for crowd in CROWDS:
                B = R.LongMemory(sym("初期板#" + t), ppl)
                if crowd != "無し":
                    for j in range(8): B.write_relearn(items[2 + j] * REQ, pK if (crowd.startswith("甲") and j < 2) else ppl[3 + j % 6])
                B.write_relearn(K * REQ, pK); B.write_relearn(U * REQ, pU); b9 = B.Y.copy(); body = B.Y - B.H
                for v, spk in (("A", pK), ("B", pU), ("D", HE)):
                    u = np.conj(REQ * spk) * body
                    for nc in NC:
                        s1 = sc(u, items[:nc]); proj = (s1[:, None] * items[:nc]).sum(0)
                        forms = {"未投影": u * spk, "投影": proj * spk, "板なし": spk}
                        if v in "AB": forms["明示"] = (K if v == "A" else U) * spk
                        for fn, key in forms.items():
                            if nc == 66 and fn != "投影": continue
                            nb = base + key * D6
                            d = lambda k: rd(nb, k) - rd(base, k)
                            sl = {"K×甲": d(K * KO), "K×乙": d(K * OT), "K×丙": d(K * HE), "傘×甲": d(U * KO), "傘×乙": d(U * OT), "傘×丙": d(U * HE)}
                            hit = [] if v == "D" else [0 if v == "A" else 1] + ([2, 3] if (crowd.startswith("甲") and v == "A") else [])
                            leak = np.array([abs(d(items[i] * spk)) for i in range(nc) if i not in hit])
                            mis = {"A": abs(d(U * pU)), "B": abs(d(K * pK)), "D": max(abs(d(K * pK)), abs(d(U * pU)))}[v]
                            extra = [d(items[2] * pK), d(items[3] * pK)] if crowd.startswith("甲") else None
                            rows.append(dict(種=sd, 組=q, 並び=arr, 混み=crowd, 差し替え=v, 候補の数=nc, 形=fn, 差=sl, 漏れの最大=float(leak.max()), 漏れの合計=float(leak.sum()), 発信元の誤帰属=float(mis), 甲宛ての別件=extra,
                                             届く先=float(d((K if v == "A" else U) * spk)) if v != "D" else None, 問いの波の大きさ=float(np.mean(np.abs(key) ** 2))))
                assert np.array_equal(b9, B.Y) and np.array_equal(f9, Fa.Y)
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 候補の一覧のバイト={n: int(items[:n].nbytes) for n in NC}, 板=int(K.nbytes), 事実の波=int(K.nbytes), 型=str(K.dtype), 板と事実の波は不変=True), 行=rows), open("result.json", "w"), ensure_ascii=False)
Av = lambda v: "%.2f" % float(np.mean(v)); rg = lambda v: "%.2f〜%.2f" % (min(v), max(v))
print("候補の一覧のバイト", {n: int(items[:n].nbytes) for n in NC})
for arr in ARR:
    for crowd in CROWDS:
        for v in "ABD":
            for nc in NC:
                for fn in ("未投影", "投影", "明示", "板なし"):
                    rr = [r for r in rows if r["並び"] == arr and r["混み"] == crowd and r["差し替え"] == v and r["候補の数"] == nc and r["形"] == fn]
                    if not rr or (arr != "基本" and fn != "投影"): continue
                    line = "%s｜%s｜%s｜候補%d｜%s: " % (arr, crowd, v, nc, fn) + " ".join("%s %s(%s)" % (n, Av([r["差"][n] for r in rr]), rg([r["差"][n] for r in rr])) for n in rr[0]["差"])
                    line += "｜誤帰属 %s 漏れ最大 %s 合計 %s 波 %s" % (rg([r["発信元の誤帰属"] for r in rr]), rg([r["漏れの最大"] for r in rr]), rg([r["漏れの合計"] for r in rr]), rg([r["問いの波の大きさ"] for r in rr]))
                    if rr[0]["甲宛ての別件"]: line += " 別件 %s" % rg([y for r in rr for y in r["甲宛ての別件"]])
                    print(line)
