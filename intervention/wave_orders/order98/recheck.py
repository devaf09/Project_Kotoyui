# order98（#3343、predict.md の条件）。python recheck.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (92, 93)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
wf = lambda h, f: (1 + h) / (1 + h + f)
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    for q_ in range(NT):
        t = "%s#%d" % (tg, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON = items[:4]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)]); D6, D8 = days[0], days[1]
        r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D); pi = lambda i, j: i * 11 + j
        F0 = R.LongMemory(sym("初期事実#" + t), days)
        for j in range(NB): F0.write_relearn(sym("背景の物%d#%s" % (j, t)) * sym("背景の人%d#%s" % (j, t)), days[4 + j % 12])
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        F1 = R.LongMemory(F0.H, days); F1.Y = F0.Y + P1 * KO * D6
        s = F1.read(K * KO); j = int(np.argmax(s)); F1.Y = F1.Y - K * KO * s[j] * days[j]; F1.write_relearn(U * KO, D6)
        fb0 = F1.Y - F1.H
        for g in ("Eあり", "Eなし"):
            E = np.zeros(D, np.complex128)
            if g == "Eあり": E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); w = wf(z.real, z.imag)
            for bc in (0, 8):
                B2 = R.LongMemory(sym("初期板2#" + t), ppl)
                for j in range(bc): B2.write_relearn(items[7 + j] * r, ppl[5 + j % 6])
                B2.write_relearn(T * r, HE); B2.write_relearn(HON * r, TE)
                real = {pi(2, 2), pi(3, 3)} | {pi(7 + j, 5 + j % 6) for j in range(bc)}
                a2 = sc(np.conj(r * HE) * (B2.Y - B2.H), items); P = (a2[:, None] * items).sum(0); n2 = float((a2 ** 2).sum()); full = P * HE * D8
                for ver in ("主", "対照1_中身を切る", "対照2_待ちを全部取り消す"):
                    fb = fb0 + w * full; C = (0 if ver.startswith("対照1") else (1 - w)) * full + np.zeros(D, np.complex128)
                    Wb = (B2.Y - B2.H) - (1.0 if ver.startswith("対照2") else w) * P * r * HE
                    def obs(fb, C, Wb, label):
                        w0 = sc(np.conj(r) * Wb, pairs); oth = np.array([w0[k] for k in range(len(w0)) if k not in real])
                        ab = sc(np.conj(r * HE) * Wb, items); Pb = (ab[:, None] * items).sum(0) * HE
                        rd = lambda body, key: float(sc(np.conj(key) * body, days)[1])
                        rows.append(dict(種=sd, 組=q_, 群=g, 板の混み=bc, 版=ver, 時点=label, w=w, W0_T丙=float(w0[pi(2, 2)]), W0_本丁=float(w0[pi(3, 3)]), W0_ほかの最大=float(oth.max()), W0_ほかの最小=float(oth.min()), 読み1_T=float(ab[2]),
                                         再読_事実の8日=rd(fb, Pb), 再読_確かめの8日=rd(C, Pb), 事実_T丙=rd(fb, T * HE) - rd(fb0, T * HE), 事実_本丙=rd(fb, HON * HE) - rd(fb0, HON * HE), 確かめ_T丙=rd(C, T * HE), 確かめ_本丙=rd(C, HON * HE),
                                         確かめの板の大きさ=float(np.mean(np.abs(C) ** 2)), 中身の合計の誤差=float(np.max(np.abs(fb - fb0 + C - (full if not ver.startswith("対照1") else w * full))))))
                    obs(fb, C, Wb, "直後(c)")
                    def follow(X, fb, C, Wb, cancel="読んで話者の分"):
                        d = sc(np.conj(P * HE) * C, days) / n2; mv = (d[:, None] * days).sum(0)
                        fb2 = fb + X * HE * mv; C2 = C - P * HE * mv
                        b = sc(np.conj(X * r) * Wb, ppl); amt = float(b[2]) if cancel == "読んで話者の分" else 1.0
                        return fb2, C2, Wb - X * r * HE * amt
                    obs(*follow(T, fb, C, Wb), "(a)Tの事")
                    obs(*follow(T, fb, C, Wb, cancel="1件分"), "(a)Tの事_1件分引く")
                    obs(*follow(HON, fb, C, Wb), "(b)本の事_否定の印なし")
                    fbu, Cu, Wu = follow(HON, fb, C, Wb)
                    Fu = R.LongMemory(F1.H, days); Fu.Y = F1.H + fb; s = Fu.read(T * HE); j = int(np.argmax(s)); Fu.Y = Fu.Y - T * HE * s[j] * days[j]; Fu.write_relearn(HON * HE, D8)
                    obs(Fu.Y - Fu.H, np.zeros(D, np.complex128), Wu, "(b)上限_否定を渡す")
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 組の候補=198, 組の候補のバイト=int(pairs.nbytes), 型="complex128"), 行=rows), open("result.json", "w"), ensure_ascii=False)
Av = lambda v: "%.2f" % float(np.mean(v)); rg = lambda v: "%.2f〜%.2f" % (min(v), max(v))
cols = ("W0_T丙", "W0_本丁", "W0_ほかの最大", "読み1_T", "再読_事実の8日", "再読_確かめの8日", "事実_T丙", "事実_本丙", "確かめ_T丙", "確かめ_本丙")
print("w", {g: rg([x["w"] for x in rows if x["群"] == g]) for g in ("Eあり", "Eなし")}, "合計の誤差の最大 %.1e" % max(x["中身の合計の誤差"] for x in rows if x["時点"] == "直後(c)"), "組の候補のバイト", int(pairs.nbytes))
for bc in (0, 8):
    for g in ("Eあり", "Eなし"):
        for ver in ("主", "対照1_中身を切る", "対照2_待ちを全部取り消す"):
            if g == "Eなし" and ver != "主": continue
            for lab in ("直後(c)", "(a)Tの事", "(a)Tの事_1件分引く", "(b)本の事_否定の印なし", "(b)上限_否定を渡す"):
                rr = [x for x in rows if x["板の混み"] == bc and x["群"] == g and x["版"] == ver and x["時点"] == lab]
                print("混み%d｜%s｜%s｜%s: " % (bc, g, ver, lab) + " ".join("%s %s(%s)" % (c, Av([x[c] for x in rr]), rg([x[c] for x in rr])) for c in cols) + " W0最小 %s" % rg([x["W0_ほかの最小"] for x in rr]))
# Eなしで版が同じか
mx = max(abs(x["W0_T丙"] - y["W0_T丙"]) + abs(x["事実_T丙"] - y["事実_T丙"]) for x in rows if x["群"] == "Eなし" and x["版"] == "主" for y in rows if y["群"] == "Eなし" and y["版"] != "主" and (y["種"], y["組"], y["板の混み"], y["時点"]) == (x["種"], x["組"], x["板の混み"], x["時点"]))
print("E なしでの、版どうしの違いの最大 %.1e" % mx)
