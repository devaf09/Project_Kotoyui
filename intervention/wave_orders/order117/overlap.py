# order117（#3509、predict.md の条件）。python overlap.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (100, 101)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
PREV = ((0, 0, 0), (3, 0, 0), (0, 1, 1), (2, 1, 2))
A_, B_ = (0, 6, 3), (0, 8, 4)
COND = {"P": (A_, B_, (3, 6, 3)), "Q": (A_, B_, (3, 8, 4)), "P′": (B_, A_, (3, 6, 3)), "Q′": (B_, A_, (3, 8, 4)), "R": (A_, B_, (3, 9, 7)), "N": (A_, B_), "S_異なる日": (A_, B_, (3, 6, 9)), "T_繰り返し": (A_, B_, (3, 6, 3), (3, 6, 3))}
rows = []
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
                wof = lambda sp: (lambda z: (1 + z.real) / (1 + z.real + z.imag))(complex(np.mean(np.conj(rep * ppl[sp]) * E)))
                for sp, it, dy in ls:
                    w = wof(sp); key = items[it] * rf; s_ = F.read(key); j = int(np.argmax(s_)); s = float(s_[j]); F.Y = F.Y + key * (w * days[dy] - s * days[j])
                    p = Sb.read(items[it] * days[j] * rs); pw = (p[:, None] * ppl).sum(0); E = E + rep * pw * (s if j == dy else 1j * s)
                    Sb.write_plain(items[it] * days[dy] * rs, ppl[sp]); C = C + (1 - w) * items[it] * ppl[sp] * rc
                sv = sc(np.conj(rc * ppl[0]) * C, items)
                b = np.zeros(18); M_ = Sb.Y - Sb.H
                for i in range(18):
                    a = sc(np.conj(items[i] * rs * ppl[0]) * M_, days); o = sum(sc(np.conj(items[i] * rs * ppl[p]) * M_, days) for p in range(1, 11)); b[i] = float(a @ o)
                row = dict(種=sd, 組=q_, 群=g, 条件=cn, 甲の次のw=wof(0), b_物6=float(b[6]), b_物8=float(b[8]), bの平均=float(b.mean()), bのほかの最大=float(np.abs(np.delete(b, [6, 8])).max()), 事実_物6の首位=int(np.argmax(F.read(items[6] * rf))))
                for form, s2 in (("元", sv), ("物別", sv * (1 - b)), ("平均", sv * (1 - b.mean()))):
                    G = (s2[:, None] * items).sum(0) * ppl[0]; c = sc(G, pairs); oth = np.abs(np.delete(c, [66, 88]))
                    row.update({form + "_物6": float(c[66]), form + "_物8": float(c[88]), form + "_ほかの最大": float(oth.max()), form + "_大きさ": float(np.mean(np.abs(G) ** 2))})
                rows.append(row)
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 型="complex128"), 行=rows), open("result.json", "w"), ensure_ascii=False)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for g in ("Eあり", "Eなし"):
    for cn in COND:
        rr = [x for x in rows if x["群"] == g and x["条件"] == cn]
        print("%s｜%s: b 物6 %s 物8 %s 平均 %s ほかの最大 %.2f｜甲の次の w %s" % (g, cn, A([x["b_物6"] for x in rr]), A([x["b_物8"] for x in rr]), A([x["bの平均"] for x in rr]), max(x["bのほかの最大"] for x in rr), A([x["甲の次のw"] for x in rr])))
        for form in ("元", "物別", "平均"):
            print("   %s: 物6 %s 物8 %s｜物8 が多い %d 物6 が多い %d｜負 物6 %d 物8 %d｜ほかの物 %.3f｜大きさ %.3f" % (form, A([x[form + "_物6"] for x in rr]), A([x[form + "_物8"] for x in rr]), sum(x[form + "_物8"] > x[form + "_物6"] for x in rr), sum(x[form + "_物6"] > x[form + "_物8"] for x in rr),
                  sum(x[form + "_物6"] < 0 for x in rr), sum(x[form + "_物8"] < 0 for x in rr), max(x[form + "_ほかの最大"] for x in rr), np.mean([x[form + "_大きさ"] for x in rr])))
    k = {(x["種"], x["組"], x["条件"]): x for x in rows if x["群"] == g}
    for a, b_ in (("P", "P′"), ("Q", "Q′"), ("R", "N")):
        print("%s｜物別の読みの差 %s と %s: 物6 最大 %.1e 物8 最大 %.1e" % (g, a, b_, max(abs(k[(sd, q, a)]["物別_物6"] - k[(sd, q, b_)]["物別_物6"]) for sd in SEEDS for q in range(NT)), max(abs(k[(sd, q, a)]["物別_物8"] - k[(sd, q, b_)]["物別_物8"]) for sd in SEEDS for q in range(NT))))
    print("%s｜物別: 2 件の差の絶対値 R %s N %s" % (g, A([abs(x["物別_物6"] - x["物別_物8"]) for x in rows if x["群"] == g and x["条件"] == "R"]), A([abs(x["物別_物6"] - x["物別_物8"]) for x in rows if x["群"] == g and x["条件"] == "N"])))
    print("%s｜S の事実 物6 の首位が 日9 %d/32" % (g, sum(x["事実_物6の首位"] == 9 for x in rows if x["群"] == g and x["条件"] == "S_異なる日")))
