import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory"]
import kotoyui_symwave as S, kotoyui_wavememory as W
D, NB, SEEDS, NT, REPS, UNS = 2048, 32, (52, 53), 16, (1, 2, 4, 8), (0, 4, 8, 16)
def sym(n): return S.sym(n, D).astype(np.complex128)
def top(sc):
    m = sc.max(); return int(np.argmax(sc)) if (sc == m).sum() == 1 else -1
READS = ("W01", "W27", "和")
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
    un = [sym("外名%d#%s" % (j, tg)) for j in range(16)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); old = sym("旧%d#%s" % (q, tg)); new = sym("新%d#%s" % (q, tg))
        cands = np.stack(th + [old, new] + ut); OLD, NEW = NB, NB + 1
        def fresh():
            a = W.Memory("W01", [sym("初期足#%s#%d" % (tg, q))]); b = W.Memory("W27", [sym("初期位#%s#%d" % (tg, q))])
            for j in range(NB): a.write(nm[j], th[j]); b.write(nm[j], th[j])
            return a, b
        def rd(a, b, key):
            x, y = a.read(key, cands), b.read(key, cands); return {"W01": x, "W27": y, "和": x + y}
        a, b = fresh(); bok = {r: [top(rd(a, b, nm[j])[r]) == j for j in range(NB)] for r in READS}
        for n in REPS:
            for corr in (True, False):
                a, b = fresh()
                for _ in range(n): a.write(k, old); b.write(k, old)
                if corr: a.write(k, new); b.write(k, new)
                done = 0
                for m in UNS:
                    while done < m: a.write(un[done], ut[done]); b.write(un[done], ut[done]); done += 1
                    sc = rd(a, b, k); r = dict(種=sd, 対象=q, 反復=n, 訂正=corr, 外=m)
                    for name in READS:
                        t = top(sc[name]); lost = 0; kept = 0
                        for j in range(NB):
                            if bok[name][j]:
                                kept += 1; lost += int(top(rd(a, b, nm[j])[name]) != j)
                        r[name] = dict(新=float(sc[name][NEW]), 旧=float(sc[name][OLD]), 首位="新" if t == NEW else "旧" if t == OLD else "同点" if t < 0 else "その他", 背景の元の正解=kept, 喪失=lost)
                    rows.append(r)
summ = {}
for corr in (True, False):
    for name in READS:
        for n in REPS:
            for m in UNS:
                rr = [r for r in rows if r["反復"] == n and r["訂正"] == corr and r["外"] == m]
                c = {x: sum(1 for r in rr if r[name]["首位"] == x) for x in ("新", "旧", "その他", "同点")}
                summ["%s %s 反復%d 外%d" % ("訂正あり" if corr else "訂正なし", name, n, m)] = dict(首位=c, 分母=len(rr), 新の得点=round(float(np.mean([r[name]["新"] for r in rr])), 3), 旧の得点=round(float(np.mean([r[name]["旧"] for r in rr])), 3),
                    喪失=sum(r[name]["喪失"] for r in rr), 背景の元の正解=sum(r[name]["背景の元の正解"] for r in rr))
for corr in ("訂正あり", "訂正なし"):
    for name in READS:
        print(corr, name)
        for n in REPS:
            print("  反復%d:" % n, " | ".join("外%d 新%d 旧%d 他%d (%.2f/%.2f) 喪失%d/%d" % (m, e["首位"]["新"], e["首位"]["旧"], e["首位"]["その他"] + e["首位"]["同点"], e["新の得点"], e["旧の得点"], e["喪失"], e["背景の元の正解"]) for m in UNS for e in [summ["%s %s 反復%d 外%d" % (corr, name, n, m)]]))
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 反復=list(REPS), 外=list(UNS), 候補=50, 保存="W01 1 本 + W27 1 本（各 2048 成分、複素数 16 バイト = 32,768 B。和の読みは 2 本で 65,536 B）"), まとめ=summ, 行=rows), open("/mnt/project-files/kotoyui_results/order79/result.json", "w"), ensure_ascii=False, indent=1)
