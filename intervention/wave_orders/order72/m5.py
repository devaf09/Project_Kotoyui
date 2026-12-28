"""#2990（predict.md の条件）。python m5.py"""
import json, time, hashlib
G = {}; exec(open("/mnt/project-files/kotoyui_results/order68/m2.py").read().split("def run(D):")[0], G)
np, S, BIND, UNB, REC, READ, NM, TH, CAND, r3 = (G[k] for k in ("np", "S", "BIND", "UNB", "REC", "READ", "NM", "TH", "CAND", "r3")); ALLW = G["WAYS"]
H_ = "/mnt/project-files/kotoyui_results/order72/"; DT = 2048; N = 32; SEEDS = range(28, 36); WAYS = {k: ALLW[k] for k in ("W01", "W27", "W31")}; sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
A = {}; Bq = {}; h_ok = True; tm = {}
for B in (1, 4):
    D = DT // B
    for seed in SEEDS:
        sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in CAND}; Hs = [S.sym("初めの波H%s#m種%d" % ("" if B == 1 else "束%d" % b, seed), D).astype(np.complex128) for b in range(B)]
        h0 = [sha(h) for h in Hs]; C = np.conj(np.stack([sy[w] for w in CAND]))
        for wn, (bd, rec, rd) in WAYS.items():
            t0 = time.time(); Ys = [h.copy() for h in Hs]
            for j in range(N): Ys[j % B] = REC[rec](Ys[j % B], BIND[bd](sy[NM[j]], sy[TH[j]]))
            def tops(Ys_):
                rs = [READ[rd](Ys_[b], Hs[b]) for b in range(B)]; o = []
                for j in range(N):
                    m = np.stack([np.real(C @ UNB[bd](rs[b], sy[NM[j]])) / D for b in range(B)]).max(axis=0); o.append(-1 if np.ptp(m) == 0 else int(np.argmax(m)))
                return o
            before = tops(Ys); a = A.setdefault((wn, B), dict(ok=0, tie=0)); a["ok"] += sum(int(before[j] == j) for j in range(N)); a["tie"] += before.count(-1)
            corr = [(30, 31), (31, 30)]                                             # （名31, 物32）、（名32, 物31）。番号は 0 始まり
            for pn, place in (("元の束", lambda i, nm: nm % B), ("順番の続き", lambda i, nm: (N + i) % B)):
                if B == 1 and pn == "順番の続き": continue
                Yc = [y.copy() for y in Ys]
                for i, (nm, th) in enumerate(corr): b = place(i, nm); Yc[b] = REC[rec](Yc[b], BIND[bd](sy[NM[nm]], sy[TH[th]]))
                after = tops(Yc); q = Bq.setdefault((wn, B, "1束" if B == 1 else pn), dict(new=0, old=0, other=0, tie=0, fix=0, brk=0, keep_ok=0, n30=0))
                for nm, th in corr:
                    t = after[nm]; q["tie" if t == -1 else "new" if t == th else "old" if t == nm else "other"] += 1
                for j in range(30):
                    q["n30"] += 1; b0, a0 = before[j] == j, after[j] == j; q["fix"] += int((not b0) and a0); q["brk"] += int(b0 and not a0); q["keep_ok"] += int(b0 and a0)
            tm[(wn, B)] = tm.get((wn, B), 0.0) + time.time() - t0
        h_ok &= all(sha(h) == x for h, x in zip(Hs, h0))
res = dict(種=list(SEEDS), 初期波Hのsha256が前後で一致=bool(h_ok),
           A_再現={"%s・%d束" % k: dict(訂正の前の正答="%d/%d" % (v["ok"], N * 8), 同点=v["tie"], 処理の秒=r3(tm[k])) for k, v in A.items()},
           B_訂正={"%s・%d束・%s" % k: dict(訂正した名の首位_新しい物=v["new"], 古い物=v["old"], ほかの語=v["other"], 同点=v["tie"], 変えていない30の名_改善=v["fix"], 破損=v["brk"], 正のまま=v["keep_ok"], 件数=v["n30"]) for k, v in Bq.items()})
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(res["初期波Hのsha256が前後で一致"])
for k, v in res["A_再現"].items(): print("A", k, v)
for k, v in res["B_訂正"].items(): print("B", k, json.dumps(v, ensure_ascii=False))
