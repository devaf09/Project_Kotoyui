"""#2988 M4b（predict.md の条件）。python m4b.py"""
import json, time, hashlib
G = {}; exec(open("/mnt/project-files/kotoyui_results/order68/m2.py").read().split("def run(D):")[0], G)
np, S, BIND, UNB, REC, READ, WAYS, SEEDS, NM, TH, CAND, r3 = (G[k] for k in ("np", "S", "BIND", "UNB", "REC", "READ", "WAYS", "SEEDS", "NM", "TH", "CAND", "r3"))
H_ = "/mnt/project-files/kotoyui_results/order71/"; D = 2048; N = 32; sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
agg = {w: dict(err=0.0, bit=0, pts=0, top_diff=0, q=0, replays=[], sec=0.0, ties=0, cls=dict(正から正=0, 正から誤=0, 誤から正=0, 誤から同じ誤り=0, 誤から別の誤り=0, 同点=0)) for w in WAYS}; h_ok = True
for seed in SEEDS:
    sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in CAND + ["初めの波H"]}; H = sy["初めの波H"]; h0 = sha(H); C = np.conj(np.stack([sy[w] for w in CAND]))
    ids = [(CAND.index(NM[j]), CAND.index(TH[j])) for j in range(N)]                         # 入力の番号の対（書いた順）
    for wn, (bd, rec, rd) in WAYS.items():
        Ys = [H.copy()]
        for j in range(N): Ys.append(REC[rec](Ys[-1], BIND[bd](sy[NM[j]], sy[TH[j]])))
        saved = {t: Ys[t].copy() for t in (8, 16, 24, 32)}; saved[0] = H
        def tops(Y, t):
            o = []
            for j in range(t):
                sc = np.real(C @ UNB[bd](READ[rd](Y, H), sy[NM[j]])); o.append(-1 if np.ptp(sc) == 0 else int(np.argmax(sc)))
            return o
        a = agg[wn]; t0 = time.time(); rebuilt = {}
        for t in range(1, N + 1):
            base = 8 * (t // 8); Y = saved[base].copy()
            for s in range(base, t): ni, ti = ids[s]; Y = REC[rec](Y, BIND[bd](sy[CAND[ni]], sy[CAND[ti]]))
            rebuilt[t] = Y; a["replays"].append(t - base)
        a["sec"] += time.time() - t0
        for t in range(1, N + 1):
            a["err"] = max(a["err"], float(np.max(np.abs(rebuilt[t] - Ys[t])))); a["bit"] += int(sha(rebuilt[t]) == sha(Ys[t])); a["pts"] += 1
            x, y = tops(Ys[t], t), tops(rebuilt[t], t); a["top_diff"] += sum(int(p != q) for p, q in zip(x, y)); a["q"] += t; a["ties"] += sum(1 for p in x if p == -1)
        x, y = tops(Ys[31], 24), tops(Ys[24], 24)
        for j in range(24):
            if x[j] == -1 or y[j] == -1: a["cls"]["同点"] += 1
            elif x[j] == j: a["cls"]["正から正" if y[j] == j else "正から誤"] += 1
            else: a["cls"]["誤から正" if y[j] == j else "誤から同じ誤り" if y[j] == x[j] else "誤から別の誤り"] += 1
    h_ok &= (sha(H) == h0)
out = {w: dict(成分ごとの差の最大=a["err"], ビットまで同じ時点="%d/%d" % (a["bit"], a["pts"]), 首位の違い="%d/%d" % (a["top_diff"], a["q"]), 元の状態で全部が同点の問い=a["ties"], 書き直しの回数の平均=r3(np.mean(a["replays"])), 書き直しの回数の最大=int(max(a["replays"])), 書き直しの秒=r3(a["sec"]), 時点31を24で代えた時の前の24組=a["cls"]) for w, a in agg.items()}
res = dict(初期波Hのsha256が前後で一致=bool(h_ok), 保存量のバイト=dict(初期波=D * 16, 保存の状態_4時点=4 * D * 16, 番号の対_28組_1番号2バイト=28 * 2 * 2, 番号の幅のビット=9, 辞書="語の名前の一覧と種の印から作り直す（記号は持たない）"), 方式=out)
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(res["初期波Hのsha256が前後で一致"], res["保存量のバイト"])
for w, o in out.items(): print(w, json.dumps(o, ensure_ascii=False))
