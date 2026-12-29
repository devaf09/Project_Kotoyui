# order107（#3400、predict.md の条件）。python hold.py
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
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D); iT, iX, iH = 24, 68, 36
        F0 = R.LongMemory(sym("初期事実#" + t), days)
        for j in range(NB): F0.write_relearn(sym("背景の物%d#%s" % (j, t)) * sym("背景の人%d#%s" % (j, t)), days[4 + j % 12])
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        F1 = R.LongMemory(F0.H, days); F1.Y = F0.Y + P1 * KO * D6
        s = F1.read(K * KO); j = int(np.argmax(s)); F1.Y = F1.Y - K * KO * s[j] * days[j]; F1.write_relearn(U * KO, D6)
        fb0 = F1.Y - F1.H
        rd = lambda body, key: float(sc(np.conj(key) * body, days)[1])
        def relearn(fb, key, val):
            s_ = sc(np.conj(key) * fb, days); j_ = int(np.argmax(s_)); return fb - key * s_[j_] * days[j_] + key * val
        def explicit(fb, Wb):
            fb = relearn(fb, T * HE, D8); b = sc(np.conj(T * r) * Wb, ppl); return fb, Wb - T * r * HE * float(b[2])
        def indep(fb, kind): return fb + X6 * HE * D8 if kind == "足す" else relearn(fb, X6 * HE, D8)
        D9 = days[2]
        def ansX(fb, Wb):
            fb = relearn(fb, X6 * HE, D9); b = sc(np.conj(X6 * r) * Wb, ppl); return fb, Wb - X6 * r * HE * float(b[2])
        for g in ("Eあり", "Eなし"):
            E = np.zeros(D, np.complex128)
            if g == "Eあり": E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
            for npend in (1, 2):
                B2 = R.LongMemory(sym("初期板2#" + t), ppl); B2.write_relearn(T * r, HE)
                if npend == 2: B2.write_relearn(X6 * r, HE)
                B2.write_relearn(HON * r, TE); W0b = B2.Y - B2.H
                for order in ("独立なし", "独立が前", "独立が後", "後_首位を読んで引く", "途中にXへ明示"):
                    fb = fb0.copy(); C = np.zeros(D, np.complex128); Wb = W0b.copy()
                    if order == "独立が前": fb = indep(fb, "足す")
                    pre = (fb.copy(), C.copy(), Wb.copy())
                    a2 = sc(np.conj(r * HE) * Wb, items); P = (a2[:, None] * items).sum(0); n2 = float((a2 ** 2).sum()); full = P * HE * D8
                    dF, dC, dW = w * full, (1 - w) * full, -w * P * r * HE
                    fb, C, Wb = fb + dF, C + dC, Wb + dW
                    Uline = HE * D8
                    post = lambda x: indep(x, "足す") if order == "独立が後" else indep(x, "学習し直し") if order == "後_首位を読んで引く" else x
                    def post2(f_, w_): return ansX(f_, w_) if order == "途中にXへ明示" else (post(f_), w_)
                    alt = post2(pre[0], pre[2] + dW) + (pre[1] + full,)   # 別案: 事実に書かない。確かめへ全部、待ちは w だけ取り消す
                    fb, Wb = post2(fb, Wb)
                    nf, nW = post2(pre[0], pre[2]); never = (nf, pre[1], nW)            # 曖昧な行が無かった時
                    rf, rW = explicit(pre[0], pre[2]); rf, rW = post2(rf, rW); ref = (rf, np.zeros(D, np.complex128), rW)  # 参照: 初めから明示
                    def rebuild(Ul, a_, w_, spk):
                        P_ = (a_.astype(np.complex128)[:, None] * items).sum(0); full_ = P_ * Ul.astype(np.complex128); w_ = float(w_)
                        return w_ * full_, (1 - w_) * full_, -w_ * P_ * r * ppl[spk]
                    def finish(name, st, undone=None):
                        f_, c_, w_b = st; w0 = sc(np.conj(r) * w_b, pairs)
                        ab = sc(np.conj(HE) * np.conj(r) * w_b, items); Pb = (ab[:, None] * items).sum(0) * HE
                        extra = dict(事実_X_9日=float(sc(np.conj(X6 * HE) * f_, days)[2] - sc(np.conj(X6 * HE) * fb0, days)[2]), 再読_事実=rd(f_, Pb), 再読_確かめ=rd(c_, Pb))
                        vals = dict(事実_T=rd(f_, T * HE) - rd(fb0, T * HE), 事実_X=rd(f_, X6 * HE) - rd(fb0, X6 * HE), 確かめ_T=rd(c_, T * HE), 確かめ_X=rd(c_, X6 * HE), 待ち_T=float(w0[iT]), 待ち_X=float(w0[iX]), 待ち_本丁=float(w0[iH]))
                        refv = dict(事実_T=rd(ref[0], T * HE) - rd(fb0, T * HE), 事実_X=rd(ref[0], X6 * HE) - rd(fb0, X6 * HE), 確かめ_T=0.0, 確かめ_X=0.0, 待ち_T=float(sc(np.conj(r) * ref[2], pairs)[iT]), 待ち_X=float(sc(np.conj(r) * ref[2], pairs)[iX]), 待ち_本丁=float(sc(np.conj(r) * ref[2], pairs)[iH]))
                        row = dict(種=sd, 組=q_, 群=g, 丙の待ち=npend, 並び=order, やり方=name, w=w, n=n2, **vals, **extra, 読みの差の最大=max(abs(vals[k] - refv[k]) for k in vals), 読みの最小=min(vals.values()),
                                   参照との差_事実=float(np.max(np.abs(f_ - ref[0]))), 参照との差_確かめ=float(np.max(np.abs(c_ - ref[1]))), 参照との差_待ち=float(np.max(np.abs(w_b - ref[2]))))
                        if undone: row.update(取消の差_事実=float(np.max(np.abs(undone[0] - never[0]))), 取消の差_確かめ=float(np.max(np.abs(undone[1] - never[1]))), 取消の差_待ち=float(np.max(np.abs(undone[2] - never[2]))))
                        rows.append(row)
                    finish("参照", ref)
                    d = sc(np.conj(P * HE) * C, days) / n2; mv = (d[:, None] * days).sum(0); b = sc(np.conj(T * r) * Wb, ppl)
                    finish("order105", (fb + T * HE * mv, C - P * HE * mv, Wb - T * r * HE * float(b[2])))
                    finish("前_今まで", (fb, C, Wb)); finish("前_別案", (alt[0], alt[2], alt[1]))
                    un = (fb - dF, C - dC, Wb - dW); f2, w2 = explicit(un[0], un[2]); finish("A", (f2, un[1], w2), un)
                    un = (alt[0], alt[2] - full, alt[1] - dW); f2, w2 = explicit(un[0], un[2]); finish("別案", (f2, un[1], w2), un)
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT), 行=rows), open("result.json", "w"), ensure_ascii=False)
A_ = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v)); M = lambda v: "%.1e" % max(v)
for npend in (2, 1):
    for order in ("独立なし", "独立が前", "独立が後", "後_首位を読んで引く", "途中にXへ明示"):
        for g in ("Eあり", "Eなし"):
            for name in ("参照", "前_今まで", "前_別案", "order105", "A", "別案"):
                rr = [x for x in rows if x["丙の待ち"] == npend and x["並び"] == order and x["群"] == g and x["やり方"] == name]
                ex = (" 取消の差 事実 %s 確かめ %s 待ち %s" % (M([x["取消の差_事実"] for x in rr]), M([x["取消の差_確かめ"] for x in rr]), M([x["取消の差_待ち"] for x in rr]))) if "取消の差_事実" in rr[0] else ""
                print("丙に%d件｜%s｜%s｜%s: 事実 T %s X %s X9日 %s｜再読 事実 %s 確かめ %s｜待ち T %s X %s 本丁 %s｜確かめ T %s X %s｜読みの差の最大 %s 読みの最小 %.2f｜参照との波の差 事実 %s 確かめ %s 待ち %s%s" % (npend, order, g, name, A_([x["事実_T"] for x in rr]), A_([x["事実_X"] for x in rr]), A_([x["事実_X_9日"] for x in rr]), A_([x["再読_事実"] for x in rr]), A_([x["再読_確かめ"] for x in rr]), A_([x["待ち_T"] for x in rr]), A_([x["待ち_X"] for x in rr]), A_([x["待ち_本丁"] for x in rr]), A_([x["確かめ_T"] for x in rr]), A_([x["確かめ_X"] for x in rr]),
                      "%.3f" % max(x["読みの差の最大"] for x in rr), min(x["読みの最小"] for x in rr), M([x["参照との差_事実"] for x in rr]), M([x["参照との差_確かめ"] for x in rr]), M([x["参照との差_待ち"] for x in rr]), ex))
