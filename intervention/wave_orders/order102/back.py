# order102（#3371、predict.md の条件）。python back.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (92, 93)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
def case(sd, q_):
    t = "種%d#%d" % (sd, q_)
    items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U, T, HON = items[:4]
    ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT, HE, TE = ppl[:4]
    days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)])
    r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
    B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
    a = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a[:, None] * items).sum(0); n1 = float((a ** 2).sum()); m = float(sc(P1, U[None, :])[0])
    def state(g, xi, wi, follow):
        X = items[xi]; E = np.zeros(D, np.complex128)
        if g: E = E + r * q * (m + 1j * (n1 - m))
        z = complex(np.mean(np.conj(r * q) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
        B2 = R.LongMemory(sym("初期板2#" + t), ppl); B2.write_relearn(X * r, ppl[wi]); B2.write_relearn(HON * r, TE)
        a2 = sc(np.conj(r * ppl[wi]) * (B2.Y - B2.H), items); P = (a2[:, None] * items).sum(0)
        Wb = (B2.Y - B2.H) - w * P * r * ppl[wi]
        if follow: Wb = Wb - X * r * ppl[wi] * float(sc(np.conj(X * r) * Wb, ppl)[wi])
        return np.conj(r) * Wb
    boards = {"曖昧": state(True, 2, 2, False), "経験なし": state(False, 2, 2, False), "解決済み": state(True, 2, 2, True), "別件": state(True, 5, 4, False), "物を替えた対": state(True, 9, 2, False)}
    return items, ppl, days, boards
rows = []
for sd in SEEDS:
    cs = [case(sd, q_) for q_ in range(NT)]
    for q_ in range(NT):
        items, ppl, days, boards = cs[q_]; boards = dict(boards); boards["取り替え"] = cs[(q_ + 1) % NT][3]["曖昧"]
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D); pi = lambda i, j: i * 11 + j
        pr = lambda i, j: items[i] * ppl[j]
        inputs = {"T×丙": ([(2, 2)], pr(2, 2) * days[2]), "本×丁": ([(3, 3)], pr(3, 3) * days[2]), "人のみ(物7×丙)": ([(7, 2)], pr(7, 2) * days[2]), "物のみ(T×人6)": ([(2, 6)], pr(2, 6) * days[2]),
                  "同じ日_片方だけ待ち": ([(2, 2), (7, 6)], (pr(2, 2) + pr(7, 6)) * days[2]), "同じ日_両方待ち": ([(2, 2), (3, 3)], (pr(2, 2) + pr(3, 3)) * days[2]),
                  "同じ日_どちらも無し": ([(7, 6), (8, 7)], (pr(7, 6) + pr(8, 7)) * days[2]), "違う日_片方だけ待ち": ([(2, 2), (7, 6)], pr(2, 2) * days[2] + pr(7, 6) * days[3])}
        for bn, Q in boards.items():
            for inn, (prs, X) in inputs.items():
                s = sc(np.conj(Q) * X, days); Gd = np.conj((s[:, None] * days).sum(0)) * X
                spk = ppl[prs[0][1]]; a = sc(np.conj(spk) * Q, items); Gp = (a[:, None] * items).sum(0) * spk
                for plan, G in (("日の案", Gd), ("人の案", Gp)):
                    c = sc(G, pairs); sz = float(np.mean(np.abs(G) ** 2)); cn = c / np.sqrt(sz) if sz > 0 else c * 0
                    named = {pi(*p) for p in prs} | {pi(2, 2), pi(3, 3), pi(5, 4), pi(9, 2)}
                    oth = np.array([c[k] for k in range(198) if k not in named])
                    rows.append(dict(種=sd, 組=q_, 板=bn, 入力=inn, 案=plan, 入力の組1=float(c[pi(*prs[0])]), 入力の組2=(float(c[pi(*prs[1])]) if len(prs) > 1 else None), T丙=float(c[24]), 本丁=float(c[36]), 別件の組=float(c[59]), 物9丙=float(c[pi(9, 2)]),
                                     ほかの最大=float(oth.max()), ほかの最小=float(oth.min()), 大きさ=sz, 首位=int(np.argmax(c)), 単位長_入力の組1=float(cn[pi(*prs[0])]), 単位長_T丙=float(cn[24]), 単位長_最大=float(cn.max()), 単位長_首位=int(np.argmax(cn))))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 日の候補のバイト=524288, 物の候補のバイト=589824, 型="complex128"), 行=rows), open("result.json", "w"), ensure_ascii=False)
A = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
for plan in ("日の案", "人の案"):
    for bn in ("曖昧", "経験なし", "解決済み", "別件", "取り替え", "物を替えた対"):
        for inn in ("T×丙", "本×丁", "人のみ(物7×丙)", "物のみ(T×人6)", "同じ日_片方だけ待ち", "同じ日_両方待ち", "同じ日_どちらも無し", "違う日_片方だけ待ち"):
            rr = [x for x in rows if x["案"] == plan and x["板"] == bn and x["入力"] == inn]
            e2 = (" 入力の組2 " + A([x["入力の組2"] for x in rr])) if rr[0]["入力の組2"] is not None else ""
            un = [x["単位長_入力の組1" if plan == "日の案" else "単位長_T丙"] for x in rr]
            print("%s｜%s｜%s: 入力の組1 %s%s T丙 %s 本丁 %s 物9丙 %s ほかの最大 %s 大きさ %s｜単位長 %s 絶対値の平均 %.2f 最大 %.2f 負の件数 %d" % (plan, bn, inn, A([x["入力の組1"] for x in rr]), e2, A([x["T丙"] for x in rr]), A([x["本丁"] for x in rr]), A([x["物9丙"] for x in rr]), A([x["ほかの最大"] for x in rr]), A([x["大きさ"] for x in rr]), A(un), np.mean(np.abs(un)), np.max(np.abs(un)), sum(u < 0 for u in un)))
