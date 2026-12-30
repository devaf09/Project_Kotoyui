# order115（#3480、predict.md の条件）。python back.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (96, 97)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
PREV = ((0, 0, 0), (3, 0, 0), (0, 1, 1), (2, 1, 2))
A_, B_ = (0, 6, 3), (0, 8, 4)
COND = {"P": (A_, B_, (3, 6, 3)), "Q": (A_, B_, (3, 8, 4)), "P′": (B_, A_, (3, 6, 3)), "Q′": (B_, A_, (3, 8, 4)), "R": (A_, B_, (3, 9, 7)), "N": (A_, B_)}
rows, waves, fin = [], {}, []
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)])
        rf, rs, rc, rep = sym("事実#" + t), sym("出どころ#" + t), sym("確かめ#" + t), sym("報告の合図#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D)
        F = R.LongMemory(sym("前日の事実#" + t), days); Sb = R.LongMemory(sym("前日の出どころ#" + t), ppl); E0 = np.zeros(D, np.complex128)
        for sp, it, dy in PREV:
            j, s = F.write_relearn(items[it] * rf, days[dy]); p = Sb.read(items[it] * days[j] * rs); pw = (p[:, None] * ppl).sum(0)
            E0 = E0 + rep * pw * (s if j == dy else 1j * s); Sb.write_plain(items[it] * days[dy] * rs, ppl[sp])
        for g, Einit in (("Eあり", E0), ("Eなし", np.zeros(D, np.complex128))):
            for cn, ls in COND.items():
                F = R.LongMemory(sym("今日の事実#" + t), days); Sb = R.LongMemory(sym("今日の出どころ#" + t), ppl); C = np.zeros(D, np.complex128); E = Einit.copy()
                wof = lambda sp: (lambda z: ((1 + z.real) / (1 + z.real + z.imag), z))(complex(np.mean(np.conj(rep * ppl[sp]) * E)))
                for ln, (sp, it, dy) in enumerate(ls, 1):
                    w, z = wof(sp); key = items[it] * rf; s_ = F.read(key); j = int(np.argmax(s_)); s = float(s_[j]); F.Y = F.Y + key * (w * days[dy] - s * days[j])
                    p = Sb.read(items[it] * days[j] * rs); pw = (p[:, None] * ppl).sum(0); E = E + rep * pw * (s if j == dy else 1j * s)
                    Sb.write_plain(items[it] * days[dy] * rs, ppl[sp]); C = C + (1 - w) * items[it] * ppl[sp] * rc
                    c = sc(np.conj(rc) * C, pairs); s6 = Sb.read(items[6] * days[3] * rs); s8 = Sb.read(items[8] * days[4] * rs)
                    rows.append(dict(種=sd, 組=q_, 群=g, 条件=cn, 行=ln, 話者=sp, 物=it, w=w, 引いた量=s, 同じ日=bool(j == dy), 確かめ_物6甲=float(c[66]), 確かめ_物8甲=float(c[88]), 確かめ_物6丁=float(c[69]), 確かめ_物8丁=float(c[91]), 確かめ_ほかの最大=float(np.abs(np.delete(c, [66, 88, 69, 91])).max()),
                                     事実_物6=float(F.read(items[6] * rf)[3]), 事実_物8=float(F.read(items[8] * rf)[4]), 出どころ_物6_甲=float(s6[0]), 出どころ_物6_丁=float(s6[3]), 出どころ_物8_甲=float(s8[0]), 出どころ_物8_丁=float(s8[3])))
                w, z = wof(0); sv = sc(np.conj(rc * ppl[0]) * C, items); G = (sv[:, None] * items).sum(0) * ppl[0]; cg = sc(G, pairs); waves[(sd, q_, g, cn)] = G
                fin.append(dict(種=sd, 組=q_, 群=g, 条件=cn, 甲の次のRe=z.real, 甲の次のIm=z.imag, 甲の次のw=w, 読み_物6甲=float(cg[66]), 読み_物8甲=float(cg[88]), 読みの大きさ=float(np.mean(np.abs(G) ** 2)), 読み_ほかの最大=float(np.delete(cg, [66, 88]).max()), 読み_ほかの最小=float(np.delete(cg, [66, 88]).min())))
dif = []
for sd in SEEDS:
    for q_ in range(NT):
        for g in ("Eあり", "Eなし"):
            for a, b in (("P", "Q"), ("P′", "Q′"), ("R", "N"), ("P", "N"), ("P", "P′")):
                dif.append(dict(種=sd, 組=q_, 群=g, 対=a + "と" + b, 波の差=float(np.max(np.abs(waves[(sd, q_, g, a)] - waves[(sd, q_, g, b)])))))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 型="complex128"), 行=rows, 終わり=fin, 読んだ波の差=dif), open("result.json", "w"), ensure_ascii=False)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for g in ("Eあり", "Eなし"):
    for cn in COND:
        for ln in range(1, len(COND[cn]) + 1):
            rr = [x for x in rows if x["群"] == g and x["条件"] == cn and x["行"] == ln]
            print("%s｜%s｜%d 行目（人%d 物%d）: w %s 引いた量 %s 同じ日 %d｜確かめ 物6甲 %s 物8甲 %s 物6丁 %s 物8丁 %s ほか %.3f｜事実 物6 %s 物8 %s｜出どころ 物6 甲 %s 丁 %s・物8 甲 %s 丁 %s" % (g, cn, ln, rr[0]["話者"], rr[0]["物"], A([x["w"] for x in rr]), A([x["引いた量"] for x in rr]), sum(x["同じ日"] for x in rr),
                  A([x["確かめ_物6甲"] for x in rr]), A([x["確かめ_物8甲"] for x in rr]), A([x["確かめ_物6丁"] for x in rr]), A([x["確かめ_物8丁"] for x in rr]), max(x["確かめ_ほかの最大"] for x in rr), A([x["事実_物6"] for x in rr]), A([x["事実_物8"] for x in rr]),
                  A([x["出どころ_物6_甲"] for x in rr]), A([x["出どころ_物6_丁"] for x in rr]), A([x["出どころ_物8_甲"] for x in rr]), A([x["出どころ_物8_丁"] for x in rr])))
        ff = [x for x in fin if x["群"] == g and x["条件"] == cn]
        print("%s｜%s｜終わり: 甲の次の Re %s Im %s w %s｜甲で読んだ波 物6甲 %s 物8甲 %s 大きさ %.3f ほか 最大 %.3f 最小 %.3f" % (g, cn, A([x["甲の次のRe"] for x in ff]), A([x["甲の次のIm"] for x in ff]), A([x["甲の次のw"] for x in ff]), A([x["読み_物6甲"] for x in ff]), A([x["読み_物8甲"] for x in ff]), np.mean([x["読みの大きさ"] for x in ff]), max(x["読み_ほかの最大"] for x in ff), min(x["読み_ほかの最小"] for x in ff)))
    for pr in ("PとQ", "P′とQ′", "RとN", "PとN", "PとP′"): print("%s｜読んだ波の差 %s: %.1e〜%.1e" % (g, pr, min(x["波の差"] for x in dif if x["群"] == g and x["対"] == pr), max(x["波の差"] for x in dif if x["群"] == g and x["対"] == pr)))
    # 2 行後から 3 行後の変化と、入れ替わり
    for cn, bk in (("P", 6), ("Q", 8), ("P′", 6), ("Q′", 8), ("R", None)):
        ch = []; follow_f = follow_s = sign_same = 0
        for sd in SEEDS:
            for q_ in range(NT):
                r2 = [x for x in rows if x["群"] == g and x["条件"] == cn and x["種"] == sd and x["組"] == q_ and x["行"] == 2][0]; r3 = [x for x in rows if x["群"] == g and x["条件"] == cn and x["種"] == sd and x["組"] == q_ and x["行"] == 3][0]
                ch.append((abs(r3["確かめ_物6甲"] - r2["確かめ_物6甲"]), abs(r3["確かめ_物8甲"] - r2["確かめ_物8甲"]), r3["事実_物6"] - r2["事実_物6"], r3["事実_物8"] - r2["事実_物8"]))
                if bk: follow_f += (r3["事実_物6"] > r3["事実_物8"]) == (bk == 6); follow_s += (r3["出どころ_物6_丁"] > r3["出どころ_物8_丁"]) == (bk == 6)
        print("%s｜%s｜2 行後から 3 行後: 確かめの変化 物6甲 最大 %.1e 物8甲 最大 %.1e｜事実の変化 物6 %s 物8 %s｜事実の強い方が裏づけた物 %s｜丁の得点の高い方が裏づけた物 %s" % (g, cn, max(x[0] for x in ch), max(x[1] for x in ch), A([x[2] for x in ch]), A([x[3] for x in ch]), ("%d/32" % follow_f) if bk else "—", ("%d/32" % follow_s) if bk else "—"))
    sg = 0; dd = []
    for sd in SEEDS:
        for q_ in range(NT):
            a = [x for x in fin if x["群"] == g and x["条件"] == "P" and x["種"] == sd and x["組"] == q_][0]; b = [x for x in fin if x["群"] == g and x["条件"] == "Q" and x["種"] == sd and x["組"] == q_][0]
            da, db = a["読み_物6甲"] - a["読み_物8甲"], b["読み_物6甲"] - b["読み_物8甲"]; sg += (da > 0) == (db > 0); dd.append(abs(da - db))
    print("%s｜甲で読んだ波の 物6 − 物8 の符号が P と Q で同じ %d/32｜その差の変化 最大 %.1e" % (g, sg, max(dd)))
