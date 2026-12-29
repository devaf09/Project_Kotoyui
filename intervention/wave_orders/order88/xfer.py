# order88（#3178、predict.md の条件）。python xfer.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_wavememory as W, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (70, 71)
sym = lambda n: S.sym(n, D).astype(np.complex128)
XI, YI = NB, NB + 1
MEMS = ("ウ単独", "首位の転送", "直近の転送_重み1", "直近の転送_割合")
rows = []; wdiff = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
    ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]; sp = [sym("発信元%d#%s" % (j, tg)) for j in range(9)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); X = sym("X%d#%s" % (q, tg)); Y = sym("Y%d#%s" % (q, tg))
        cands = np.stack(th + [X, Y] + ut)
        scenes = {"N_名だけ": ([k]*8, k, [k]), "訂正_本人": ([k*sp[0]]*8, k*sp[0], [k*sp[i] for i in range(9)]), "訂正_別人": ([k*sp[0]]*8, k*sp[8], [k*sp[i] for i in range(9)]),
                  "誤報_中の1人": ([k*sp[i] for i in range(8)], k*sp[0], [k*sp[i] for i in range(9)]), "誤報_別人": ([k*sp[i] for i in range(8)], k*sp[8], [k*sp[i] for i in range(9)])}
        for sname, (xs, yk, allk) in scenes.items():
            waves = {}
            for mem in MEMS:
                L = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
                for j in range(NB): L.write_relearn(nm[j], th[j])
                bok = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
                Sm = W.Memory("W27", [sym("初期位#%s#%d" % (tg, q))]); ws = []
                def write(key, vi):
                    val = cands[vi]
                    if mem == "ウ単独": L.write_relearn(key, val); ws.append(1.0); return
                    Sm.write(key, val)
                    if mem == "首位の転送": j, w = R.transfer(Sm, L, key, weighted=True); ws.append(w)
                    elif mem == "直近の転送_重み1": L.write_relearn(key, val, weight=1.0); ws.append(1.0)
                    else:
                        s = R.short_read(Sm, key, cands); a = max(float(s[vi]), 0.0); b = max(float(np.max(np.delete(s, vi))), 0.0); w = a/(a+b) if a+b > 0 else 0.0
                        L.write_relearn(key, val, weight=w); ws.append(w)
                for key in xs: write(key, XI)
                write(yk, YI); waves[mem] = L.Y.copy()
                a = L.read(yk); b = sum(L.read(x) for x in allk)
                lab = lambda s: "Y" if int(np.argmax(s)) == YI else ("X" if int(np.argmax(s)) == XI else "その他")
                now = [int(np.argmax(L.read(nm[j]))) == j for j in range(NB)]
                rows.append(dict(種=sd, 対象=q, 場面=sname, 記憶=mem, b_X=float(b[XI]), b_Y=float(b[YI]), b_首位=lab(b), a_X=float(a[XI]), a_Y=float(a[YI]), a_首位=lab(a),
                                 Yの重み=ws[-1], Xの重みの平均=float(np.mean(ws[:-1])), 喪失=sum(1 for i in range(NB) if bok[i] and not now[i]), 背景の元の正解=sum(bok)))
            wdiff.append(float(np.max(np.abs(waves["ウ単独"] - waves["直近の転送_重み1"]))))
A = lambda v: round(float(np.mean(v)), 3)
summ = {"ウ単独と直近の転送_重み1の波の差の最大": max(wdiff)}
for sname in ("N_名だけ", "訂正_本人", "訂正_別人", "誤報_中の1人", "誤報_別人"):
    for mem in MEMS:
        rr = [r for r in rows if r["場面"] == sname and r["記憶"] == mem]
        d = [r["b_Y"] - r["b_X"] for r in rr]
        e = dict(分母=len(rr), b_X=A([r["b_X"] for r in rr]), b_Y=A([r["b_Y"] for r in rr]), b_Y引くXの幅=[round(min(d), 3), round(max(d), 3)], b_首位={x: sum(1 for r in rr if r["b_首位"] == x) for x in ("X", "Y", "その他")},
                 a_X=A([r["a_X"] for r in rr]), a_Y=A([r["a_Y"] for r in rr]), a_首位={x: sum(1 for r in rr if r["a_首位"] == x) for x in ("X", "Y", "その他")},
                 Yの重み=A([r["Yの重み"] for r in rr]), Xの重みの平均=A([r["Xの重みの平均"] for r in rr]), 喪失="%d/%d" % (sum(r["喪失"] for r in rr), sum(r["背景の元の正解"] for r in rr)))
        summ[sname + "｜" + mem] = e
        print(sname, mem, "b X%.2f Y%.2f 差幅%s 首位%s | a X%.2f Y%.2f %s | 重み Y%.2f X%.2f | 喪失%s" % (e["b_X"], e["b_Y"], e["b_Y引くXの幅"], e["b_首位"], e["a_X"], e["a_Y"], e["a_首位"], e["Yの重み"], e["Xの重みの平均"], e["喪失"]))
print("波の差", summ["ウ単独と直近の転送_重み1の波の差の最大"])
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=50), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
