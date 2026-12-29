# order101（#3364、predict.md の条件）。python expr.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (92, 93)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
rows = []
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON = items[:4]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)])
        r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        def state(g, X, wi, follow, hon=True):
            E = np.zeros(D, np.complex128)
            if g: E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
            B2 = R.LongMemory(sym("初期板2#" + t), ppl); B2.write_relearn(X * r, ppl[wi])
            if hon: B2.write_relearn(HON * r, TE)
            a2 = sc(np.conj(r * ppl[wi]) * (B2.Y - B2.H), items); P = (a2[:, None] * items).sum(0)
            Wb = (B2.Y - B2.H) - w * P * r * ppl[wi]
            if follow: Wb = Wb - X * r * ppl[wi] * float(sc(np.conj(X * r) * Wb, ppl)[wi])
            return np.conj(r) * Wb
        boards = {"曖昧": state(True, T, 2, False), "経験なし": state(False, T, 2, False), "解決済み": state(True, T, 2, True), "別件": state(True, items[5], 4, False), "曖昧_本丁なし": state(True, T, 2, False, hon=False)}
        inputs = {"両方一致": (2, 2), "物のみ": (2, 6), "人のみ": (7, 2), "両方違う": (7, 6), "本×丁": (3, 3), "別件の組": (5, 4)}
        for bn, Q in boards.items():
            for inn, (ii, pj) in inputs.items():
                X = items[ii] * ppl[pj] * days[2]
                cosv = float(np.real(np.vdot(Q, X)) / (np.linalg.norm(Q) * np.linalg.norm(X)))
                dsc = sc(np.conj(Q) * X, days); oth = np.delete(dsc, 2)
                r1 = sc(np.conj(ppl[pj]) * Q, items); r2 = sc(np.conj(items[ii]) * Q, ppl)
                rows.append(dict(種=sd, 組=q_, 板=bn, 入力=inn, 丸ごとのcos=cosv, 正しい日=float(dsc[2]), ほかの最大=float(oth.max()), ほかの最小=float(oth.min()), 差=float(dsc[2] - oth.max()), 首位が正しい日=bool(np.argmax(dsc) == 2), 全候補の最大=float(dsc.max()),
                                 読み1_入力の物=float(r1[ii]), 読み1_最大=float(r1.max()), 読み1_首位=int(np.argmax(r1)), 読み2_入力の人=float(r2[pj]), 読み2_最大=float(r2.max()), 読み2_首位=int(np.argmax(r2)), 板の大きさ=float(np.mean(np.abs(Q) ** 2))))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 日の候補のバイト=int(days.nbytes), 型="complex128"), 行=rows), open("result.json", "w"), ensure_ascii=False)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
print("丸ごとの cos の絶対値の最大 %.3f" % max(abs(x["丸ごとのcos"]) for x in rows), "日の候補のバイト", int(days.nbytes))
for bn in ("曖昧", "経験なし", "解決済み", "別件", "曖昧_本丁なし"):
    for inn in ("両方一致", "物のみ", "人のみ", "両方違う", "本×丁", "別件の組"):
        rr = [x for x in rows if x["板"] == bn and x["入力"] == inn]
        print("%s｜%s: 正しい日 %s ほかの最大 %s 差 %s 首位が正しい日 %d/32 全候補の最大 %s｜読み1 入力の物 %s 最大 %s｜読み2 入力の人 %s 最大 %s" % (bn, inn, A([x["正しい日"] for x in rr]), A([x["ほかの最大"] for x in rr]), A([x["差"] for x in rr]), sum(x["首位が正しい日"] for x in rr), A([x["全候補の最大"] for x in rr]), A([x["読み1_入力の物"] for x in rr]), A([x["読み1_最大"] for x in rr]), A([x["読み2_入力の人"] for x in rr]), A([x["読み2_最大"] for x in rr])))
d = [abs(x["正しい日"] - y["正しい日"]) for x in rows if x["板"] == "経験なし" for y in rows if y["板"] == "解決済み" and (y["種"], y["組"], y["入力"]) == (x["種"], x["組"], x["入力"])]
print("経験なしと解決済みの、正しい日の差の絶対値: 平均 %.3f 最大 %.3f" % (np.mean(d), max(d)))
