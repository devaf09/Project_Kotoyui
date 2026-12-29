# order92（#3261、predict.md の条件）。python reillum.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (78, 79)
sym = lambda n: S.sym(n, D).astype(np.complex128)
XI, YI, S0 = NB, NB + 1, NB + 2 + 16
SCENES = ("A_未返答", "B_返答済み", "C_無依頼", "D_別件だけ", "E_この名はa_別件はb", "自発の反復", "撤回", "第三者")
rows = []
for sd in SEEDS:
    tg = "種%d" % sd; rng = np.random.default_rng(sd)
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    REQ, ANS = sym("依頼#%s" % tg), sym("返答#%s" % tg); onm = [sym("ほかの名%d#%s" % (j, tg)) for j in range(8)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); k2 = sym("別件の名%d#%s" % (q, tg)); X = sym("X%d#%s" % (q, tg)); Y = sym("Y%d#%s" % (q, tg))
        src = [sym("話者%d_%d#%s" % (i, q, tg)) for i in range(9)]; cands = np.stack(th + [X, Y] + ut + src)
        for swap in (False, True):
            a, b = (1, 0) if swap else (0, 1); va, vb = (YI, XI) if swap else (XI, YI)
            for crowd in (0, 8):
                for place in ("別の波", "同じ波"):
                    for sc in SCENES:
                        F = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
                        for j in range(NB): F.write_relearn(nm[j], th[j])
                        Ev = F if place == "同じ波" else R.LongMemory(sym("初期出来事#%s#%d" % (tg, q)), cands)
                        for j in range(crowd): Ev.write_relearn(onm[j]*REQ, cands[S0 + 3 + (j % 6)])
                        F.write_relearn(k*src[0], cands[XI]); F.write_relearn(k*src[1], cands[YI])
                        if sc in ("A_未返答", "B_返答済み", "E_この名はa_別件はb", "撤回"): Ev.write_relearn(k*REQ, src[a])
                        if sc == "D_別件だけ": Ev.write_relearn(k2*REQ, src[a])
                        if sc == "E_この名はa_別件はb": Ev.write_relearn(k2*REQ, src[b])
                        if sc in ("B_返答済み", "自発の反復"): F.write_relearn(k*src[a], cands[va])
                        if sc == "撤回": F.write_relearn(k*src[a], cands[vb])
                        if sc in ("B_返答済み", "撤回"): Ev.write_relearn(k*ANS, src[a])
                        if sc == "第三者": F.write_relearn(k*src[2], cands[vb])
                        f0, e0 = F.Y.copy(), Ev.Y.copy()
                        rq = np.conj(k*REQ)*(Ev.Y - Ev.H); an = np.conj(k*ANS)*(Ev.Y - Ev.H); d = rq - an
                        mag = np.abs(d); dph = np.where(mag > 0, d/np.where(mag > 0, mag, 1), 0)
                        forms = {"主_差の大きさを残す": d, "対照1_位相だけ": dph, "対照2_依頼だけ": rq, "対照3_人が選ぶ": src[a], "対照4_でたらめ": src[int(rng.integers(0, 9))]}
                        if place == "同じ波": forms = {"対照5_同じ波": d}
                        for fname, w in forms.items():
                            s = F.read(k*w); rest = np.delete(s, [XI, YI])
                            top = int(np.argmax(s)) if np.max(np.abs(s)) > 0 else -1
                            ds = R.scores(w, cands)[S0:S0+9]
                            rows.append(dict(種=sd, 対象=q, 交換=swap, 混み=crowd, 場面=sc, 形=fname, 相手の発言=float(s[va]), もう片方の発言=float(s[vb]), ほかの最大=float(rest.max()), 全部の最大=float(s.max()),
                                             首位=("相手の発言" if top == va else "もう片方の発言" if top == vb else "無し" if top < 0 else "その他"), 問いの波の大きさ=float(np.mean(np.abs(w)**2)),
                                             差が指す相手の得点=float(ds[a]), 差が指す首位が相手=bool(int(np.argmax(ds)) == a and ds.max() > 0)))
                        assert np.array_equal(f0, F.Y) and np.array_equal(e0, Ev.Y)
Av = lambda v: round(float(np.mean(v)), 3); rg = lambda v: [round(float(min(v)), 3), round(float(max(v)), 3)]
summ = {}
for crowd in (0, 8):
    for fname in ("主_差の大きさを残す", "対照1_位相だけ", "対照2_依頼だけ", "対照3_人が選ぶ", "対照4_でたらめ", "対照5_同じ波"):
        for sc in SCENES:
            rr = [r for r in rows if r["混み"] == crowd and r["形"] == fname and r["場面"] == sc]
            e = dict(分母=len(rr), 相手の発言=Av([r["相手の発言"] for r in rr]), 相手の発言の幅=rg([r["相手の発言"] for r in rr]), もう片方の発言=Av([r["もう片方の発言"] for r in rr]), もう片方の幅=rg([r["もう片方の発言"] for r in rr]),
                     ほかの最大の幅=rg([r["ほかの最大"] for r in rr]), 全部の最大=Av([r["全部の最大"] for r in rr]), 全部の最大の幅=rg([r["全部の最大"] for r in rr]),
                     首位={x: sum(1 for r in rr if r["首位"] == x) for x in ("相手の発言", "もう片方の発言", "その他", "無し")}, 問いの波の大きさ=Av([r["問いの波の大きさ"] for r in rr]),
                     差が指す相手の得点=Av([r["差が指す相手の得点"] for r in rr]), 差が指す首位が相手=sum(1 for r in rr if r["差が指す首位が相手"]))
            summ["混み%d｜%s｜%s" % (crowd, fname, sc)] = e
            if sc in SCENES[:5] or fname.startswith("主"): print("混み%d" % crowd, fname, sc, "相手%.2f%s 片方%.2f%s ほか最大%s 全最大%.2f%s 首位%s 大きさ%.2f 指す%d" % (e["相手の発言"], e["相手の発言の幅"], e["もう片方の発言"], e["もう片方の幅"], e["ほかの最大の幅"], e["全部の最大"], e["全部の最大の幅"], list(e["首位"].values()), e["問いの波の大きさ"], e["差が指す首位が相手"]))
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=59, 混み=[0, 8], 再照射の前後で波は不変=True), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
