# order105（#3385、predict.md の条件）。python two.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (92, 93)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
rows = []
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON = items[:4]; X6 = items[6]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)]); D6, D8 = days[0], days[1]
        r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D); iT, iX, iH = 2 * 11 + 2, 6 * 11 + 2, 3 * 11 + 3
        F0 = R.LongMemory(sym("初期事実#" + t), days)
        for j in range(NB): F0.write_relearn(sym("背景の物%d#%s" % (j, t)) * sym("背景の人%d#%s" % (j, t)), days[4 + j % 12])
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        F1 = R.LongMemory(F0.H, days); F1.Y = F0.Y + P1 * KO * D6
        s = F1.read(K * KO); j = int(np.argmax(s)); F1.Y = F1.Y - K * KO * s[j] * days[j]; F1.write_relearn(U * KO, D6)
        fb0 = F1.Y - F1.H
        rd = lambda body, key: float(sc(np.conj(key) * body, days)[1])
        for g in ("Eあり", "Eなし"):
            E = np.zeros(D, np.complex128)
            if g == "Eあり": E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
            for npend in (0, 1, 2):
                for other in (True, False):
                    if npend == 0 and not other: continue
                    B2 = R.LongMemory(sym("初期板2#" + t), ppl)
                    if npend >= 1: B2.write_relearn(T * r, HE)
                    if npend >= 2: B2.write_relearn(X6 * r, HE)
                    if other: B2.write_relearn(HON * r, TE)
                    W = B2.Y - B2.H
                    a2 = sc(np.conj(r * HE) * W, items); P = (a2[:, None] * items).sum(0); n2 = float((a2 ** 2).sum()); full = P * HE * D8
                    fb = fb0 + w * full; C = (1 - w) * full; Wb = W - w * P * r * HE
                    def obs(fb, C, Wb, label):
                        w0 = sc(np.conj(r) * Wb, pairs); o = np.argsort(-w0)
                        ap = sc(np.conj(HE) * np.conj(r) * Wb, items); G = (ap[:, None] * items).sum(0) * HE; gc = sc(G, pairs)
                        fT, fX = rd(fb, T * HE) - rd(fb0, T * HE), rd(fb, X6 * HE) - rd(fb0, X6 * HE); cT, cX = rd(C, T * HE), rd(C, X6 * HE)
                        rows.append(dict(種=sd, 組=q_, 群=g, 丙の待ち=npend, 別人=other, 時点=label, w=w, n=n2, a_T=float(a2[2]), a_X=float(a2[6]), a_ほかの最大=float(np.delete(a2, [2, 6]).max()),
                                         待ち_T=float(w0[iT]), 待ち_X=float(w0[iX]), 待ち_本丁=float(w0[iH]), W0_首位=int(o[0]), W0_ほかの最大=float(np.delete(w0, [iT, iX, iH]).max()),
                                         戻す_T=float(gc[iT]), 戻す_X=float(gc[iX]), 戻す_本丁=float(gc[iH]), 戻す_首位=int(np.argmax(gc)),
                                         事実_T=fT, 事実_X=fX, 確かめ_T=cT, 確かめ_X=cX, 中身の合計=fT + fX + cT + cX))
                    obs(fb, C, Wb, "直後")
                    if npend == 0: continue
                    for nm, Y in (("明示T", T), ("明示X", X6)):
                        if npend == 1 and nm == "明示X": continue
                        d = sc(np.conj(P * HE) * C, days) / n2; mv = (d[:, None] * days).sum(0)
                        b = sc(np.conj(Y * r) * Wb, ppl)
                        obs(fb + Y * HE * mv, C - P * HE * mv, Wb - Y * r * HE * float(b[2]), nm)
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 型="complex128", T丙=iT, X丙=iX, 本丁=iH), 行=rows), open("result.json", "w"), ensure_ascii=False)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for npend in (1, 2, 0):
    for other in (True, False):
        for g in ("Eあり", "Eなし"):
            for lab in ("直後", "明示T", "明示X"):
                rr = [x for x in rows if x["丙の待ち"] == npend and x["別人"] == other and x["群"] == g and x["時点"] == lab]
                if not rr: continue
                top = [x["W0_首位"] for x in rr]; gt = [x["戻す_首位"] for x in rr]
                print("丙に%d件｜別人%s｜%s｜%s: n %s a_T %s a_X %s｜待ち T %s X %s 本丁 %s｜事実 T %s X %s｜確かめ T %s X %s｜合計 %s｜戻す T %s X %s 本丁 %s｜W0首位 T %d X %d 本丁 %d ほか %d｜戻す首位 T %d X %d ほか %d｜差の絶対値 待ち %.3f a %.3f 戻す %.3f" % (
                    npend, "在り" if other else "無し", g, lab, A([x["n"] for x in rr]), A([x["a_T"] for x in rr]), A([x["a_X"] for x in rr]), A([x["待ち_T"] for x in rr]), A([x["待ち_X"] for x in rr]), A([x["待ち_本丁"] for x in rr]),
                    A([x["事実_T"] for x in rr]), A([x["事実_X"] for x in rr]), A([x["確かめ_T"] for x in rr]), A([x["確かめ_X"] for x in rr]), A([x["中身の合計"] for x in rr]), A([x["戻す_T"] for x in rr]), A([x["戻す_X"] for x in rr]), A([x["戻す_本丁"] for x in rr]),
                    top.count(iT), top.count(iX), top.count(iH), sum(v not in (iT, iX, iH) for v in top), gt.count(iT), gt.count(iX), sum(v not in (iT, iX) for v in gt),
                    np.mean([abs(x["待ち_T"] - x["待ち_X"]) for x in rr]), np.mean([abs(x["a_T"] - x["a_X"]) for x in rr]), np.mean([abs(x["戻す_T"] - x["戻す_X"]) for x in rr])))
