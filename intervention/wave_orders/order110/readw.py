# order110（#3424、predict.md の条件）。python readw.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (92, 93)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
rows = []
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON = items[:4]; X6 = items[6]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
        r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D); iT, iX, iH = 24, 68, 36
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        B2 = R.LongMemory(sym("初期板2#" + t), ppl); B2.write_relearn(T * r, HE); B2.write_relearn(X6 * r, HE); B2.write_relearn(HON * r, TE); W0b = B2.Y - B2.H
        cancel = lambda Wb, Y: Wb - Y * r * HE * float(sc(np.conj(Y * r) * Wb, ppl)[2])
        def ask(Wb, Y):
            s_ = sc(np.conj(Y * r) * Wb, ppl); j_ = int(np.argmax(s_)); return Wb - Y * r * s_[j_] * ppl[j_] + Y * r * HE
        for g in ("Eあり", "Eなし"):
            E = np.zeros(D, np.complex128)
            if g == "Eあり": E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
            a2 = sc(np.conj(r * HE) * W0b, items)          # 行の記録: 見立ての得点
            def obs(order, when, Wb, active, refW):
                w0 = sc(np.conj(r) * Wb, pairs); s = sc(np.conj(HE) * np.conj(r) * Wb, items)
                rw0 = sc(np.conj(r) * refW, pairs); rs = sc(np.conj(HE) * np.conj(r) * refW, items)
                for form, s2 in (("抑えない", s), ("掛け算", s * (1 - w * a2) if active else s), ("引き算", s - w * a2 if active else s), ("参照", rs)):
                    G = (s2[:, None] * items).sum(0) * HE; c = sc(G, pairs); oth = np.delete(c, [iT, iX, iH])
                    rows.append(dict(種=sd, 組=q_, 群=g, 並び=order, 時点=when, 読み=form, w=w, a_T=float(a2[2]), a_X=float(a2[6]), wa_T=float(w * a2[2]), wa_X=float(w * a2[6]),
                                     板_T=float((rw0 if form == "参照" else w0)[iT]), 板_X=float((rw0 if form == "参照" else w0)[iX]), 板_本丁=float((rw0 if form == "参照" else w0)[iH]),
                                     戻る_T=float(c[iT]), 戻る_X=float(c[iX]), 戻る_本丁=float(c[iH]), ほかの最大=float(oth.max()), ほかの最小=float(oth.min()), 参照との差=float(np.max(np.abs(Wb - refW)))))
            refA = cancel(W0b, T); refB = cancel(refA, X6); refC = ask(refA, T)
            obs("ア_X未回答", "明示の前", W0b, True, refA); obs("ア_X未回答", "明示の後", cancel(W0b, T), False, refA)
            Wx = cancel(W0b, X6)
            obs("イ_途中にXへ明示", "明示の前", Wx, True, refB); obs("イ_途中にXへ明示", "明示の後", cancel(Wx, T), False, refB)
            obs("ウ_Tを問い直す", "問い直しの後", ask(W0b, T), True, refC)
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 型="complex128"), 行=rows), open("result.json", "w"), ensure_ascii=False)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for g in ("Eあり", "Eなし"):
    rr = [x for x in rows if x["群"] == g and x["並び"] == "ア_X未回答" and x["時点"] == "明示の前" and x["読み"] == "掛け算"]
    print("%s: w %s a_T %s a_X %s｜w×a T %s X %s｜1 を超える件数 T %d X %d" % (g, A([x["w"] for x in rr]), A([x["a_T"] for x in rr]), A([x["a_X"] for x in rr]), A([x["wa_T"] for x in rr]), A([x["wa_X"] for x in rr]), sum(x["wa_T"] > 1 for x in rr), sum(x["wa_X"] > 1 for x in rr)))
for order, when in (("ア_X未回答", "明示の前"), ("ア_X未回答", "明示の後"), ("イ_途中にXへ明示", "明示の前"), ("イ_途中にXへ明示", "明示の後"), ("ウ_Tを問い直す", "問い直しの後")):
    for g in ("Eあり", "Eなし"):
        for form in ("抑えない", "掛け算", "引き算", "参照"):
            rr = [x for x in rows if x["群"] == g and x["並び"] == order and x["時点"] == when and x["読み"] == form]
            print("%s｜%s｜%s｜%s: 板 T %s X %s 本丁 %s｜戻る T %s X %s 本丁 %s｜負の件数 T %d X %d｜ほかの最大 %s 最小 %s｜板の参照との差 %.1e" % (order, when, g, form, A([x["板_T"] for x in rr]), A([x["板_X"] for x in rr]), A([x["板_本丁"] for x in rr]), A([x["戻る_T"] for x in rr]), A([x["戻る_X"] for x in rr]), A([x["戻る_本丁"] for x in rr]),
                  sum(x["戻る_T"] < 0 for x in rr), sum(x["戻る_X"] < 0 for x in rr), A([x["ほかの最大"] for x in rr]), A([x["ほかの最小"] for x in rr]), max(x["参照との差"] for x in rr)))
