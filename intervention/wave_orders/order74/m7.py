"""#2998（predict.md の条件）。python m7.py"""
import json, time, hashlib
G = {}; exec(open("/mnt/project-files/kotoyui_results/order68/m2.py").read().split("def run(D):")[0], G)
np, S, BIND, UNB, REC, READ, NM, TH, CAND, r3 = (G[k] for k in ("np", "S", "BIND", "UNB", "REC", "READ", "NM", "TH", "CAND", "r3")); ALLW = G["WAYS"]
H_ = "/mnt/project-files/kotoyui_results/order74/"; DT = 2048; N = 32; B = 4; D = DT // B; SEEDS = range(36, 44); WAYS = {k: ALLW[k] for k in ("W27", "W31")}; sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
CONDS = {"①同じ2組をもう一度": [(30, 30), (31, 31)], "②未使用の名33と34": [(32, 32), (33, 33)], "③訂正": [(30, 31), (31, 30)]}; DEST = (2, 3)
out = {}; h_ok = True; t0 = time.time(); ties = 0
for wn, (bd, rec, rd) in WAYS.items():
    per_seed = {c: [] for c in CONDS}; cls = {c: dict(ア=0, イ=0, ウ=0) for c in CONDS}; dsc = {c: {"受けた束": dict(dc=[], dw=[]), "ほかの束": dict(dc=[], dw=[])} for c in CONDS}; base_ok = 0
    for seed in SEEDS:
        sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in CAND}; Hs = [S.sym("初めの波H束%d#m種%d" % (b, seed), D).astype(np.complex128) for b in range(B)]; h0 = [sha(h) for h in Hs]; C = np.conj(np.stack([sy[w] for w in CAND]))
        Ys = [h.copy() for h in Hs]
        for j in range(N): Ys[j % B] = REC[rec](Ys[j % B], BIND[bd](sy[NM[j]], sy[TH[j]]))
        def look(Ys_):
            global ties
            rs = [READ[rd](Ys_[b], Hs[b]) for b in range(B)]; o = []
            for j in range(30):
                sc = np.stack([np.real(C @ UNB[bd](rs[b], sy[NM[j]])) / D for b in range(B)]); m = sc.max(axis=0); ties += int(np.ptp(m) == 0); w = m.copy(); w[j] = -9
                o.append(dict(top=int(np.argmax(m)), own=int(np.argmax(sc[j % B])), c=float(m[j]), w=float(w.max())))
            return o
        bf = look(Ys); base_ok += sum(int(bf[j]["top"] == j) for j in range(30))
        for cn, writes in CONDS.items():
            Yc = [y.copy() for y in Ys]
            for (nm, th), b in zip(writes, DEST): Yc[b] = REC[rec](Yc[b], BIND[bd](sy[NM[nm]], sy[TH[th]]))
            af = look(Yc); nb = 0
            for j in range(30):
                if bf[j]["top"] != j: continue
                g = "受けた束" if j % B in DEST else "ほかの束"; dsc[cn][g]["dc"].append(af[j]["c"] - bf[j]["c"]); dsc[cn][g]["dw"].append(af[j]["w"] - bf[j]["w"])
                if af[j]["top"] != j:
                    nb += 1; cls[cn]["ア" if (bf[j]["own"] == j and af[j]["own"] != j) else "イ" if (bf[j]["own"] == j and af[j]["own"] == j) else "ウ"] += 1
            per_seed[cn].append(nb)
        h_ok &= all(sha(h) == x for h, x in zip(Hs, h0))
    worst = [max(CONDS, key=lambda c: per_seed[c][i]) if sorted((per_seed[c][i] for c in CONDS), reverse=True)[0] > sorted((per_seed[c][i] for c in CONDS), reverse=True)[1] else "並ぶ" for i in range(len(SEEDS))]
    out[wn] = dict(書き込みの前に正答="%d/240" % base_ok, 種ごとの破損=per_seed, 合計={c: sum(v) for c, v in per_seed.items()}, 種ごとに単独で一番多い条件={c: worst.count(c) for c in list(CONDS) + ["並ぶ"]},
                   破損の分け=cls, 得点の変化の平均={c: {g: dict(正答=r3(np.mean(v["dc"])), 一番強い誤答=r3(np.mean(v["dw"])), 件数=len(v["dc"])) for g, v in d.items()} for c, d in dsc.items()})
res = dict(種=list(SEEDS), 初期波Hのsha256が前後で一致=bool(h_ok), 同点=ties, 処理の秒=r3(time.time() - t0), 方式=out)
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if k != "方式"})
for wn, o in out.items():
    for k, v in o.items(): print(wn, k, json.dumps(v, ensure_ascii=False))
