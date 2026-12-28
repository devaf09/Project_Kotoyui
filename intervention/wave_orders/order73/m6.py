"""#2994（predict.md の条件）。python m6.py"""
import json, time, hashlib
G = {}; exec(open("/mnt/project-files/kotoyui_results/order68/m2.py").read().split("def run(D):")[0], G)
np, S, BIND, UNB, REC, READ, NM, TH, CAND, r3 = (G[k] for k in ("np", "S", "BIND", "UNB", "REC", "READ", "NM", "TH", "CAND", "r3")); ALLW = G["WAYS"]
H_ = "/mnt/project-files/kotoyui_results/order73/"; DT = 2048; N = 32; B = 4; D = DT // B; SEEDS = range(28, 36); WAYS = {k: ALLW[k] for k in ("W27", "W31")}; sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
CONDS = {"①同じ2組をもう一度": [(30, 30), (31, 31)], "②未使用の名33と34": [(32, 32), (33, 33)], "③訂正": [(30, 31), (31, 30)], "④何もしない": []}; DEST = (2, 3)
out = {}; h_ok = True; t0 = time.time(); ties = 0
for wn, (bd, rec, rd) in WAYS.items():
    brk = {c: set() for c in CONDS}; fix = {c: 0 for c in CONDS}; base_ok = 0
    for seed in SEEDS:
        sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in CAND}; Hs = [S.sym("初めの波H束%d#m種%d" % (b, seed), D).astype(np.complex128) for b in range(B)]; h0 = [sha(h) for h in Hs]; C = np.conj(np.stack([sy[w] for w in CAND]))
        Ys = [h.copy() for h in Hs]
        for j in range(N): Ys[j % B] = REC[rec](Ys[j % B], BIND[bd](sy[NM[j]], sy[TH[j]]))
        def tops(Ys_):
            global ties
            rs = [READ[rd](Ys_[b], Hs[b]) for b in range(B)]; o = []
            for j in range(30):
                m = np.stack([np.real(C @ UNB[bd](rs[b], sy[NM[j]])) / D for b in range(B)]).max(axis=0); ties += int(np.ptp(m) == 0); o.append(int(np.argmax(m)))
            return o
        before = tops(Ys); base_ok += sum(int(before[j] == j) for j in range(30))
        for cn, writes in CONDS.items():
            Yc = [y.copy() for y in Ys]
            for (nm, th), b in zip(writes, DEST): Yc[b] = REC[rec](Yc[b], BIND[bd](sy[NM[nm]], sy[TH[th]]))
            after = tops(Yc)
            for j in range(30):
                if before[j] == j and after[j] != j: brk[cn].add((seed, j))
                if before[j] != j and after[j] == j: fix[cn] += 1
        h_ok &= all(sha(h) == x for h, x in zip(Hs, h0))
    inb = lambda s: sum(1 for (_, j) in s if j % B in DEST); o = {}
    for cn in CONDS: o[cn] = dict(破損=len(brk[cn]), その中で_書き込みを受けた束の名=inb(brk[cn]), ほかの束の名=len(brk[cn]) - inb(brk[cn]), 改善=fix[cn])
    for a, b in (("③訂正", "②未使用の名33と34"), ("③訂正", "①同じ2組をもう一度"), ("②未使用の名33と34", "①同じ2組をもう一度")):
        o["%s と %s" % (a, b)] = dict(両方で破損=len(brk[a] & brk[b]), 前だけ=len(brk[a] - brk[b]), 後だけ=len(brk[b] - brk[a]))
    o["訂正の前に正答だった元の30の名"] = "%d/240" % base_ok; out[wn] = o
res = dict(種=list(SEEDS), 初期波Hのsha256が前後で一致=bool(h_ok), 同点=ties, 処理の秒=r3(time.time() - t0), 件数=dict(書き込みを受けた束の名=112, ほかの束の名=128), 方式=out)
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if k != "方式"})
for wn, o in out.items():
    for k, v in o.items(): print(wn, k, json.dumps(v, ensure_ascii=False))
