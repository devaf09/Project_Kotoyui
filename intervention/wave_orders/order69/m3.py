"""#2981 M3（predict.md の条件）。python m3.py"""
import json, time, hashlib, csv
G = {}; exec(open("/mnt/project-files/kotoyui_results/order68/m2.py").read().split("def run(D):")[0], G)
np, S, BIND, UNB, REC, READ, WAYS, NS, SEEDS, NM, TH, UN, CAND, r3, ZERO = (G[k] for k in ("np", "S", "BIND", "UNB", "REC", "READ", "WAYS", "NS", "SEEDS", "NM", "TH", "UN", "CAND", "r3", "ZERO"))
H_ = "/mnt/project-files/kotoyui_results/order69/"; DT = 2048; rows = []; sha_ok = True; summ = {}
for B in (1, 2, 4):
    D = DT // B; agg = {}; tm = {w: 0.0 for w in WAYS}
    for seed in SEEDS:
        sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in CAND}; Hs = [S.sym("初めの波H%s#m種%d" % ("" if B == 1 else "束%d" % b, seed), D).astype(np.complex128) for b in range(B)]
        h0 = [hashlib.sha256(h.tobytes()).hexdigest() for h in Hs]; C = np.conj(np.stack([sy[w] for w in CAND]))
        for wn, (bd, rec, rd) in WAYS.items():
            t0 = time.time(); Ys = [h.copy() for h in Hs]; done = 0
            for N in NS:
                for j in range(done, N): Ys[j % B] = REC[rec](Ys[j % B], BIND[bd](sy[NM[j]], sy[TH[j]]))
                done = N; rs = [READ[rd](Ys[b], Hs[b]) for b in range(B)]; a = agg.setdefault((wn, N), dict(ok_s=0, ok_a=0, un_top=0, un_max=[]))
                sc_all = lambda k: np.stack([np.real(C @ UNB[bd](rs[b], sy[k])) / D for b in range(B)])
                for j in range(N):
                    sc = sc_all(NM[j]); a["ok_s"] += int(np.argmax(sc[j % B]) == j); a["ok_a"] += int(np.argmax(sc.max(axis=0)) == j)
                for u in UN:
                    m = sc_all(u).max(axis=0); a["un_top"] += int(np.argmax(m) < N); a["un_max"].append(m[:N].max())
            tm[wn] += time.time() - t0
        sha_ok &= all(hashlib.sha256(h.tobytes()).hexdigest() == x for h, x in zip(Hs, h0))
    for (wn, N), a in agg.items():
        tot = N * len(SEEDS)
        for rdn, ok in (("指定", a["ok_s"]), ("全束", a["ok_a"])):
            rows.append(dict(方式=wn, 総成分=DT, 束の数=B, 束の成分=D, 組の数=N, 読み方=rdn, 正答=ok, 件数=tot, 正答の割合=r3(ok / tot), 記録していない名の首位が記録済みの物=a["un_top"], 記録していない名の件数=16 * len(SEEDS), 記録していない名の最大の得点の平均=r3(np.mean(a["un_max"])), 補助の情報のビット=(0 if rdn == "全束" or B == 1 else N * (B.bit_length() - 1)), 記憶の波のバイト=DT * 16, 初期波のバイト=DT * 16, 方式ごとの処理の秒=r3(tm[wn])))
        summ.setdefault(wn, {})["束%d N=%d" % (B, N)] = "指定 %d/%d、全束 %d/%d、記録していない名 首位 %d/128・最大 %.3f" % (a["ok_s"], tot, a["ok_a"], tot, a["un_top"], np.mean(a["un_max"]))
with open(H_ + "m3_ledger.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
res = dict(初期波Hのsha256が前後で一致=bool(sha_ok), 零に成った成分の数=ZERO[0], 行の数=len(rows), まとめ=summ)
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(res["初期波Hのsha256が前後で一致"], res["零に成った成分の数"], len(rows))
for wn, o in summ.items():
    for k, v in o.items(): print(wn, k, v)
