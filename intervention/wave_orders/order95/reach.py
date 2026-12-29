# order95（#3312、predict.md の条件）。python reach.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS, EPS = 2048, 32, 16, (84, 85), 1e-6
sym = lambda n: S.sym(n, D).astype(np.complex128)
sc = R.scores
VARIANTS = "ABCDEFG"; CROWDS = ("無し", "無関係8件", "甲への別件2件を含む8件"); ARR = ("基本", "問いの順の交換", "組の交換")
CTRL = ("主", "c1_依頼を両方から除く", "c2_読みだけ依頼を除く", "c3_読みだけ話者を替える", "c4_両方で話者を替える")
rows = []; nbytes = {}
for sd in SEEDS:
    tg = "種%d" % sd
    for q in range(NT):
        t = "%s#%d" % (tg, q)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U = items[0], items[1]          # 2..9 混みの物、10..17 使わない物
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(9)]); KO, OT, HE = ppl[0], ppl[1], ppl[2]    # 甲、乙、丙。3..8 ほかの人
        days = np.stack([sym("日%d#%s" % (i, t)) for i in range(16)]); D6, D7, D9 = days[0], days[1], days[2]
        REQ0 = sym("依頼#" + t); ONE = np.ones(D, np.complex128); alias = sym("別の呼び名#" + t); rnd = sym("乱数の話者#" + t)
        bgk = [sym("背景の物%d#%s" % (j, t)) * sym("背景の人%d#%s" % (j, t)) for j in range(NB)]
        nbytes = dict(板=int(K.nbytes), 事実の波=int(K.nbytes), 候補の一覧=int(items.nbytes + ppl.nbytes + days.nbytes), 候補の数=int(len(items) + len(ppl) + len(days)), 型=str(K.dtype))
        # 事実の波（9 行目まで。全部の条件で共通）
        F = R.LongMemory(sym("初期事実#" + t), days)
        for j in range(NB): F.write_relearn(bgk[j], days[3 + j % 13])
        for arr in ARR:
            pK, pU = (OT, KO) if arr == "組の交換" else (KO, OT)       # K を聞く相手、傘を聞く相手
            iK, iU = (1, 0) if arr == "組の交換" else (0, 1)
            Fa = R.LongMemory(F.H, days); Fa.Y = F.Y.copy()
            Fa.write_relearn(K * pK, D7); Fa.write_relearn(U * pU, D9)                                   # 1、2 行目
            for key in (K * pK, U * pU):                                                                    # 3、4 行目（否定は外部指定）
                s = Fa.read(key); j = int(np.argmax(s)); Fa.Y = Fa.Y - key * s[j] * days[j]
            for j in range(3): Fa.write_relearn(items[10 + j] * HE, days[3 + j])                           # 7〜9 行目
            f9 = Fa.Y.copy()
            slots = {"K×甲": K * KO, "K×乙": K * OT, "K×丙": K * HE, "傘×甲": U * KO, "傘×乙": U * OT, "傘×丙": U * HE}
            before = {n: float(Fa.read(k)[0]) for n, k in slots.items()}
            for crowd in CROWDS:
                for ctrl in CTRL:
                    REQw = ONE if ctrl.startswith("c1") else REQ0; REQr = ONE if ctrl[:2] in ("c1", "c2") else REQ0
                    wname = (lambda p: p * alias) if ctrl.startswith("c4") else (lambda p: p)                # 板に書く時の話者の記号
                    B = R.LongMemory(sym("初期板#" + t), ppl)
                    if crowd != "無し":
                        for j in range(8):
                            whom = pK if (crowd.startswith("甲") and j < 2) else ppl[3 + j % 6]
                            B.write_relearn(items[2 + j] * REQw, wname(whom))
                    asks = [(K, pK), (U, pU)]
                    if arr == "問いの順の交換": asks = asks[::-1]
                    for it, who in asks: B.write_relearn(it * REQw, wname(who))                            # 5、6 行目
                    b9 = B.Y.copy(); body = B.Y - B.H
                    for v in VARIANTS:
                        spk = {"A": pK, "B": pU, "C": pK, "D": HE, "E": None, "F": pK, "G": pK}[v]
                        said = {"A": [], "B": [], "C": [U], "D": [], "E": [], "F": [K, U], "G": [K]}[v]
                        row = dict(種=sd, 組=q, 並び=arr, 混み=crowd, 対照=ctrl, 差し替え=v)
                        if spk is None:
                            row.update(読み1=None, 読み2=None, 軸2=None); rows.append(row); continue
                        rs = rnd if ctrl.startswith("c3") else (spk * alias if ctrl.startswith("c4") else spk)
                        u = np.conj(REQr * rs) * body; s1 = sc(u, items); o = np.delete(s1, [0, 1]); top = int(np.argmax(s1))
                        extra = [float(s1[2]), float(s1[3])] if crowd.startswith("甲") else None
                        row["読み1"] = dict(K=float(s1[0]), 傘=float(s1[1]), ほかの最大=float(o.max()), 甲宛ての別件=extra, 首位=("K" if top == 0 else "傘" if top == 1 else "別件" if (crowd.startswith("甲") and top in (2, 3)) else "その他"), 解いた波の大きさ=float(np.mean(np.abs(u) ** 2)))
                        r2 = {}
                        for it, nm in ((K, "K"), (U, "傘")):
                            if not any(it is x for x in said): continue
                            s2 = sc(np.conj(it * REQr) * body, ppl); j2 = int(np.argmax(s2)); me = iK if spk is KO else (1 if spk is OT else 2)
                            # 話者の番号（甲 0、乙 1、丙 2）。c4 では板の人の記号が付け替わるので、候補も付け替えて照らす
                            if ctrl.startswith("c4"): s2 = sc(np.conj(it * REQr) * body, ppl * alias); j2 = int(np.argmax(s2))
                            spi = 0 if spk is KO else 1 if spk is OT else 2
                            r2[nm] = dict(甲=float(s2[0]), 乙=float(s2[1]), ほかの最大=float(np.delete(s2, [0, 1]).max()), 首位が話者=bool(j2 == spi), 首位=("甲" if j2 == 0 else "乙" if j2 == 1 else "その他"))
                        row["読み2"] = r2 or None
                        ax = {}
                        forms = {"主": None}
                        if ctrl == "主" and not said:
                            forms = {"主_板を解いた波": u * spk, "板なし": spk}
                            if v in "AB": forms["上限_人が物を渡す"] = (K if v == "A" else U) * spk
                        elif not said: forms = {"主_板を解いた波": u * spk}
                        else: forms = {"物の語で書く": None}
                        for fn, key in forms.items():
                            Y = f9.copy()
                            if key is None:
                                for it in said: Y = Y + it * spk * D6
                            else: Y = Y + key * D6
                            G = R.LongMemory(Fa.H, days); G.Y = Y
                            ax[fn] = {n: float(G.read(k)[0]) - before[n] for n, k in slots.items()}
                            if crowd.startswith("甲"): ax[fn]["別件×K を聞いた相手"] = [float(G.read(items[2 + j] * pK)[0] - Fa.read(items[2 + j] * pK)[0]) for j in range(2)]
                        row["軸2"] = ax; rows.append(row)
                    assert np.array_equal(b9, B.Y) and np.array_equal(f9, Fa.Y)
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 組=NT, 容量=nbytes, 板と事実の波は不変=True), 行=rows), open("result.json", "w"), ensure_ascii=False)
# まとめ
Av = lambda v: round(float(np.mean(v)), 2); rg = lambda v: "%.2f〜%.2f" % (min(v), max(v))
def pick(**kw): return [r for r in rows if all(r[k] == x for k, x in kw.items())]
print("容量", nbytes)
for arr in ARR:
    for crowd in CROWDS:
        for ctrl in CTRL:
            if (arr != "基本" and ctrl != "主"): continue
            for v in "ABCDFG":
                rr = pick(並び=arr, 混み=crowd, 対照=ctrl, 差し替え=v); r1 = [r["読み1"] for r in rr]
                line = "%s｜%s｜%s｜%s 読み1 K %s(%s) 傘 %s(%s) ほか最大 %s 首位 K%d 傘%d 別件%d 他%d" % (arr, crowd, ctrl, v, Av([x["K"] for x in r1]), rg([x["K"] for x in r1]), Av([x["傘"] for x in r1]), rg([x["傘"] for x in r1]), rg([x["ほかの最大"] for x in r1]), *[sum(1 for x in r1 if x["首位"] == n) for n in ("K", "傘", "別件", "その他")])
                if r1[0]["甲宛ての別件"]: line += " 別件 %s" % rg([y for x in r1 for y in x["甲宛ての別件"]])
                for nm in ("K", "傘"):
                    r2 = [r["読み2"][nm] for r in rr if r["読み2"] and nm in r["読み2"]]
                    if r2: line += "｜読み2(%s) 甲 %s 乙 %s ほか最大 %s 首位が話者 %d 首位 甲%d 乙%d" % (nm, Av([x["甲"] for x in r2]), Av([x["乙"] for x in r2]), rg([x["ほかの最大"] for x in r2]), sum(x["首位が話者"] for x in r2), sum(x["首位"] == "甲" for x in r2), sum(x["首位"] == "乙" for x in r2))
                print(line)
                if ctrl == "主":
                    for fn in rr[0]["軸2"]:
                        a = [r["軸2"][fn] for r in rr]
                        l2 = "    軸2 %s: " % fn + " ".join("%s %s(%s)" % (n, Av([x[n] for x in a]), rg([x[n] for x in a])) for n in ("K×甲", "K×乙", "K×丙", "傘×甲", "傘×乙", "傘×丙"))
                        if "別件×K を聞いた相手" in a[0]: l2 += " 別件 %s" % rg([y for x in a for y in x["別件×K を聞いた相手"]])
                        print(l2)
