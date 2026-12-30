# order112（#3449、predict.md の条件）。python order.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NT, SEEDS = 2048, 16, (94, 95)
sym = lambda n: S.sym(n, D).astype(np.complex128); sc = R.scores
SC = {"37": ("明示", "問い直し"), "82": ("問い直し", "明示"), "15": ("省略", "問い直し"), "64": ("問い直し", "省略")}
rows = []; keep = {}
for sd in SEEDS:
    for q_ in range(NT):
        t = "種%d#%d" % (sd, q_)
        items = np.stack([sym("物%d#%s" % (i, t)) for i in range(18)]); K, U = items[:2]; A, B = items[2], items[6]
        ppl = np.stack([sym("人%d#%s" % (i, t)) for i in range(11)]); KO, OT = ppl[:2]
        r, q = sym("依頼#" + t), sym("経路_物を補う#" + t)
        pairs = (items[:, None, :] * ppl[None, :, :]).reshape(-1, D); OTH = [22, 66]
        B1 = R.LongMemory(sym("初期板1#" + t), ppl); B1.write_relearn(K * r, KO); B1.write_relearn(U * r, OT)
        a_ = sc(np.conj(r * KO) * (B1.Y - B1.H), items); P1 = (a_[:, None] * items).sum(0); n1 = float((a_ ** 2).sum()); m = float(sc(P1, U[None, :])[0])
        def ask(Wb, Y):
            s_ = sc(np.conj(Y * r) * Wb, ppl); j_ = int(np.argmax(s_)); return Wb - Y * r * s_[j_] * ppl[j_] + Y * r * KO
        cancel = lambda Wb, Y: Wb - Y * r * KO * float(sc(np.conj(Y * r) * Wb, ppl)[0])
        for g in ("Eあり", "Eなし"):
            E = np.zeros(D, np.complex128)
            if g == "Eあり": E = E + r * q * (m + 1j * (n1 - m))
            z = complex(np.mean(np.conj(r * q) * E)); w = (1 + z.real) / (1 + z.real + z.imag)
            for name, (l3, l4) in SC.items():
                Wb = np.zeros(D, np.complex128); rec = None
                for ln, op in enumerate(("問いA", "問いB", l3, l4, "乙の行"), 1):
                    if op == "問いA" or op == "問い直し": Wb = ask(Wb, A)
                    elif op == "問いB": Wb = ask(Wb, B)
                    elif op == "明示": Wb = cancel(Wb, A)
                    elif op == "省略": rec = sc(np.conj(r * KO) * Wb, items)
                    w0 = sc(np.conj(r) * Wb, pairs); row = dict(種=sd, 組=q_, 群=g, 場面=name, 行=ln, 操作=op, w=w, 板_A甲=float(w0[22]), 板_B甲=float(w0[66]), 板_ほかの最大=float(np.delete(w0, OTH).max()),
                                                           記録=rec is not None, a_A=None if rec is None else float(rec[2]), a_B=None if rec is None else float(rec[6]))
                    for sp, P_, tag, iA, iB in ((KO, 0, "甲", 22, 66), (OT, 1, "乙", 23, 67)):
                        s = sc(np.conj(sp) * np.conj(r) * Wb, items)
                        s2 = s * (1 - w * rec) if (rec is not None and tag == "甲") else s
                        for form, sv in (("抑えない", s), ("掛け算", s2)):
                            G = (sv[:, None] * items).sum(0) * sp; c = sc(G, pairs); oth = np.delete(c, [iA, iB])
                            row.update({"%s_%s_A" % (tag, form): float(c[iA]), "%s_%s_B" % (tag, form): float(c[iB]), "%s_%s_大きさ" % (tag, form): float(np.mean(np.abs(G) ** 2)), "%s_%s_ほかの最大" % (tag, form): float(oth.max()), "%s_%s_ほかの最小" % (tag, form): float(oth.min())})
                            if tag == "乙": row["乙_%s_A甲" % form] = float(c[22]); row["乙_%s_B甲" % form] = float(c[66])
                    rows.append(row); keep[(sd, q_, g, name, ln)] = (Wb.copy(), None if rec is None else rec.copy(), row)
pairsd = []
for (sd, q_, g, name, ln), (Wb, rec, row) in keep.items():
    if name not in ("37", "15"): continue
    o = "82" if name == "37" else "64"; W2, rec2, row2 = keep[(sd, q_, g, o, ln)]
    d = dict(種=sd, 組=q_, 群=g, 対=name + "と" + o, 行=ln, 板の波の差=float(np.max(np.abs(Wb - W2))), 記録の有無が違う=(rec is None) != (rec2 is None), aの差=None if (rec is None or rec2 is None) else float(np.max(np.abs(rec - rec2))))
    for k in ("甲_抑えない_A", "甲_抑えない_B", "甲_掛け算_A", "甲_掛け算_B", "乙_抑えない_A", "乙_抑えない_B", "乙_掛け算_A", "乙_掛け算_B", "乙_掛け算_大きさ"): d["差_" + k] = abs(row[k] - row2[k])
    pairsd.append(d)
Ed = []
for (sd, q_, g, name, ln), (Wb, rec, row) in keep.items():
    if g != "Eあり": continue
    row2 = keep[(sd, q_, "Eなし", name, ln)][2]
    Ed.append(dict(場面=name, 行=ln, 甲=max(abs(row[k] - row2[k]) for k in ("甲_掛け算_A", "甲_掛け算_B")), 乙=max(abs(row[k] - row2[k]) for k in ("乙_掛け算_A", "乙_掛け算_B", "乙_掛け算_大きさ")), 板=max(abs(row[k] - row2[k]) for k in ("板_A甲", "板_B甲"))))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NT, 型="complex128"), 行=rows, 対の差=pairsd, Eの差=Ed), open("result.json", "w"), ensure_ascii=False)
A_ = lambda v: "%.2f(%.2f〜%.2f)" % (float(np.mean(v)), min(v), max(v))
rr = [x for x in rows if x["場面"] == "37" and x["行"] == 1]
for g in ("Eあり", "Eなし"): print("w %s %s" % (g, A_([x["w"] for x in rr if x["群"] == g])))
for name in SC:
    for g in ("Eあり", "Eなし"):
        for ln in range(1, 6):
            rr = [x for x in rows if x["場面"] == name and x["群"] == g and x["行"] == ln]
            aa = [x["a_A"] for x in rr if x["記録"]]; ab = [x["a_B"] for x in rr if x["記録"]]
            print("%s｜%s｜%d 行目（%s）: 板 A %s B %s｜記録 %s｜甲 抑えない A %s B %s｜甲 掛け算 A %s B %s｜乙 掛け算 A乙 %s B乙 %s 大きさ %.4f(最大 %.4f)｜甲の抑えない読みのほか 最大 %.2f 最小 %.2f" % (name, g, ln, rr[0]["操作"], A_([x["板_A甲"] for x in rr]), A_([x["板_B甲"] for x in rr]),
                  ("a_A %s a_B %s" % (A_(aa), A_(ab))) if aa else "無し", A_([x["甲_抑えない_A"] for x in rr]), A_([x["甲_抑えない_B"] for x in rr]), A_([x["甲_掛け算_A"] for x in rr]), A_([x["甲_掛け算_B"] for x in rr]),
                  A_([x["乙_掛け算_A"] for x in rr]), A_([x["乙_掛け算_B"] for x in rr]), np.mean([x["乙_掛け算_大きさ"] for x in rr]), max(x["乙_掛け算_大きさ"] for x in rr), max(x["甲_抑えない_ほかの最大"] for x in rr), min(x["甲_抑えない_ほかの最小"] for x in rr)))
for pr in ("37と82", "15と64"):
    for g in ("Eあり", "Eなし"):
        for ln in range(1, 6):
            dd = [x for x in pairsd if x["対"] == pr and x["群"] == g and x["行"] == ln]; ad = [x["aの差"] for x in dd if x["aの差"] is not None]
            print("対 %s｜%s｜%d 行目: 板の波の差 %.1e〜%.1e｜記録の有無が違う %d/32｜a の差 %s｜甲 抑えない A %.3f B %.3f｜甲 掛け算 A %s B %s｜乙 掛け算 A %.3f B %.3f 大きさ %.4f（どれも最大）" % (pr, g, ln, min(x["板の波の差"] for x in dd), max(x["板の波の差"] for x in dd), sum(x["記録の有無が違う"] for x in dd), ("最大 %.3f" % max(ad)) if ad else "無し",
                  max(x["差_甲_抑えない_A"] for x in dd), max(x["差_甲_抑えない_B"] for x in dd), A_([x["差_甲_掛け算_A"] for x in dd]), A_([x["差_甲_掛け算_B"] for x in dd]), max(x["差_乙_掛け算_A"] for x in dd), max(x["差_乙_掛け算_B"] for x in dd), max(x["差_乙_掛け算_大きさ"] for x in dd)))
for name in SC:
    print("E あり と E なし の差（最大）｜%s: " % name + " ".join("%d 行目 板 %.1e 甲 %.2f 乙 %.1e" % (ln, max(x["板"] for x in Ed if x["場面"] == name and x["行"] == ln), max(x["甲"] for x in Ed if x["場面"] == name and x["行"] == ln), max(x["乙"] for x in Ed if x["場面"] == name and x["行"] == ln)) for ln in range(1, 6)))
