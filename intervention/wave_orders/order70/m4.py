"""#2985 M4（predict.md の条件）。python m4.py"""
import json, time, hashlib
G = {}; exec(open("/mnt/project-files/kotoyui_results/order68/m2.py").read().split("def run(D):")[0], G)
np, S, BIND, UNB, REC, READ, WAYS, SEEDS, NM, TH, UN, CAND, r3 = (G[k] for k in ("np", "S", "BIND", "UNB", "REC", "READ", "WAYS", "SEEDS", "NM", "TH", "UN", "CAND", "r3"))
H_ = "/mnt/project-files/kotoyui_results/order70/"; D = 2048; N = 32; TS = (1, 7, 8, 9, 16, 31, 32); sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
agg = {}; ro_ok = True; h_ok = True; t0 = time.time()
for seed in SEEDS:
    sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in CAND + ["初めの波H"]}; H = sy["初めの波H"]; h0 = sha(H); C = np.conj(np.stack([sy[w] for w in CAND]))
    for wn, (bd, rec, rd) in WAYS.items():
        Ys = [H.copy()]
        for j in range(N): Ys.append(REC[rec](Ys[-1], BIND[bd](sy[NM[j]], sy[TH[j]])))
        d = [Ys[t] - Ys[t - 1] for t in range(1, N + 1)]; d8 = [Ys[8 * k] - Ys[8 * (k - 1)] for k in range(1, 5)]
        tops = lambda Y, t: [int(np.argmax(np.real(C @ UNB[bd](READ[rd](Y, H), sy[NM[j]])))) for j in range(t)]
        for t in TS:
            true = Ys[t]; tt = tops(true, t)
            ri = H.copy()
            for s in range(t): ri = ri + d[s]
            k = t // 8; ru = H.copy()
            for s in range(k): ru = ru + d8[s]
            for mn, rec_Y, restorable in (("ア 各時点を保存", Ys[t].copy(), True), ("イ 差分を順に足す", ri, True), ("ウ 8回ごとに合わせる", ru, t % 8 == 0)):
                a = agg.setdefault((wn, mn, t), dict(err=0.0, chg=0, n=0, ok=restorable, lost=0, lost_n=0, kept=0, kept_n=0))
                a["err"] = max(a["err"], float(np.max(np.abs(rec_Y - true)))); rt = tops(rec_Y, t); a["chg"] += sum(int(x != y) for x, y in zip(tt, rt)); a["n"] += t
                base = 8 * k if mn.startswith("ウ") else t
                a["lost"] += sum(int(tt[j] != rt[j]) for j in range(base, t)); a["lost_n"] += t - base; a["kept"] += sum(int(tt[j] != rt[j]) for j in range(base)); a["kept_n"] += base
        # 読み出しだけの確かめ
        Y = Ys[N].copy(); untouched = Ys[N].copy(); before = sha(Y)
        for nm in NM[:N] + UN: _ = np.real(C @ UNB[bd](READ[rd](Y, H), sy[nm]))
        ro_ok &= (sha(Y) == before == sha(untouched))
    h_ok &= (sha(H) == h0)
out = {}
for (wn, mn, t), a in agg.items():
    out.setdefault(wn, {}).setdefault(mn, {})["時点%d" % t] = dict(戻せる=a["ok"], 成分ごとの差の最大=float("%.3g" % a["err"]), 首位が変わった問い="%d/%d" % (a["chg"], a["n"]), その中で_欠けた組="%d/%d" % (a["lost"], a["lost_n"]), その中で_それより前の組="%d/%d" % (a["kept"], a["kept_n"]))
res = dict(読み出しだけで状態が変わらない=bool(ro_ok), 初期波Hのsha256が前後で一致=bool(h_ok), 処理の秒=r3(time.time() - t0), 履歴の保存量のバイト={"ア 各時点を保存": N * D * 16, "イ 差分を順に足す": N * D * 16, "ウ 8回ごとに合わせる": (N // 8) * D * 16}, 方式=out)
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if k != "方式"})
for wn, o in out.items():
    for mn, v in o.items():
        print(wn, mn, " | ".join("%s: %s%s 変%s(欠%s 前%s)" % (k[2:], "" if x["戻せる"] else "×", x["成分ごとの差の最大"], x["首位が変わった問い"], x["その中で_欠けた組"], x["その中で_それより前の組"]) for k, x in v.items()))
