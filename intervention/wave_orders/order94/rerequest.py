# order94（#3271、predict.md の条件）。python rerequest.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS, EPS = 2048, 32, 16, (82, 83), 1e-6
sym = lambda n: S.sym(n, D).astype(np.complex128)
XI, YI, S0 = NB, NB + 1, NB + 2 + 16
SCENES = {"N_初めての依頼": (1, 0, 0), "R1_依頼_返事1回_再依頼": (1, 1, 1), "R2_依頼_返事2回_再依頼": (1, 2, 1), "Z_無依頼": (0, 0, 0)}
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    REQ = sym("依頼#%s" % tg); onm = [sym("ほかの名%d#%s" % (j, tg)) for j in range(8)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); X = sym("X%d#%s" % (q, tg)); Y = sym("Y%d#%s" % (q, tg))
        src = [sym("話者%d_%d#%s" % (i, q, tg)) for i in range(9)]; cands = np.stack(th + [X, Y] + ut + src)
        F = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
        for j in range(NB): F.write_relearn(nm[j], th[j])
        F.write_relearn(k*src[0], cands[XI]); F.write_relearn(k*src[1], cands[YI]); f0 = F.Y.copy()
        for swap in (False, True):
            a = 1 if swap else 0; va, vb = (YI, XI) if swap else (XI, YI)
            for crowd in (0, 8):
                for sc, (n1, nrep, n2) in SCENES.items():
                    for cancel in (1, 2):
                        P = R.LongMemory(sym("初期板#%s#%d" % (tg, q)), cands)
                        for j in range(crowd): P.write_relearn(onm[j]*REQ, cands[S0 + 3 + (j % 6)])
                        bgs0 = [float(P.read(onm[j]*REQ)[S0 + 3 + (j % 6)]) for j in range(crowd)]
                        if n1: P.write_relearn(k*REQ, src[a])
                        sub = []
                        for _ in range(nrep):
                            if cancel == 1: P.Y = P.Y - k*REQ*src[a]
                            else:
                                s = P.read(k*REQ); j = int(np.argmax(s)); sub.append((j == S0 + a, float(s[j]))); P.Y = P.Y - k*REQ*s[j]*cands[j]
                        rr = P.write_relearn(k*REQ, src[a]) if n2 else None
                        w = np.conj(k*REQ)*(P.Y - P.H); s = F.read(k*w); live = np.max(np.abs(s)) > EPS; top = int(np.argmax(s)) if live else -1
                        bg = [P.read(onm[j]*REQ) for j in range(crowd)]
                        rows.append(dict(種=sd, 対象=q, 交換=swap, 混み=crowd, 場面=sc, 取り消し=cancel, 相手の発言=float(s[va]), もう片方の発言=float(s[vb]), 全部の最大=float(s.max()),
                                         首位=("相手の発言" if top == va else "もう片方の発言" if top == vb else "無し" if top < 0 else "その他"), 問いの波の大きさ=float(np.mean(np.abs(w)**2)), 板の中の相手=float(R.scores(w, cands)[S0 + a]),
                                         別件の首位が正しい=sum(int(np.argmax(bg[j]) == S0 + 3 + (j % 6)) for j in range(crowd)), 別件の得点=[float(bg[j][S0 + 3 + (j % 6)]) for j in range(crowd)], 別件の得点_前=bgs0,
                                         取り消しで引いた=sub, 再依頼の時に引いた=(None if rr is None else [bool(rr[0] == S0 + a), rr[1]])))
        assert np.array_equal(f0, F.Y)
Av = lambda v: round(float(np.mean(v)), 3) if len(v) else None; rg = lambda v: [round(float(min(v)), 3), round(float(max(v)), 3)] if len(v) else None
summ = {}
for crowd in (0, 8):
    for cancel in (1, 2):
        for sc in SCENES:
            rr = [r for r in rows if r["混み"] == crowd and r["取り消し"] == cancel and r["場面"] == sc]
            bga = [x for r in rr for x in r["別件の得点"]]; bgb = [x for r in rr for x in r["別件の得点_前"]]
            e = dict(分母=len(rr), 相手の発言=Av([r["相手の発言"] for r in rr]), 相手の発言の幅=rg([r["相手の発言"] for r in rr]), 全部の最大=Av([r["全部の最大"] for r in rr]), 全部の最大の幅=rg([r["全部の最大"] for r in rr]),
                     首位={x: sum(1 for r in rr if r["首位"] == x) for x in ("相手の発言", "もう片方の発言", "その他", "無し")}, 問いの波の大きさ=Av([r["問いの波の大きさ"] for r in rr]), 板の中の相手=Av([r["板の中の相手"] for r in rr]), 板の中の相手の幅=rg([r["板の中の相手"] for r in rr]),
                     別件の首位が正しい="%d/%d" % (sum(r["別件の首位が正しい"] for r in rr), crowd*len(rr)), 別件の得点=Av(bga), 別件の得点の幅=rg(bga), 別件の得点_前=Av(bgb), 別件の得点_前の幅=rg(bgb),
                     取り消しの首位が相手_回ごと=[sum(1 for r in rr if r["取り消しで引いた"][i][0]) for i in range(len(rr[0]["取り消しで引いた"]))], 取り消しで引いた量_回ごと=[rg([r["取り消しで引いた"][i][1] for r in rr]) for i in range(len(rr[0]["取り消しで引いた"]))],
                     再依頼の時に引いた量=rg([r["再依頼の時に引いた"][1] for r in rr if r["再依頼の時に引いた"]]), 再依頼の時に引いた首位が相手=sum(1 for r in rr if r["再依頼の時に引いた"] and r["再依頼の時に引いた"][0]))
            summ["混み%d｜取り消し%d｜%s" % (crowd, cancel, sc)] = e
            print("混み%d 取消%d" % (crowd, cancel), sc, "相手%.2f%s 全最大%.2f%s 首位%s 大きさ%.2f 板の相手%.2f%s 別件%s 得点%s%s(前%s%s) 取消%s%s 再依頼で引いた%s 相手%d" % (e["相手の発言"], e["相手の発言の幅"], e["全部の最大"], e["全部の最大の幅"], list(e["首位"].values()), e["問いの波の大きさ"], e["板の中の相手"], e["板の中の相手の幅"], e["別件の首位が正しい"], e["別件の得点"], e["別件の得点の幅"], e["別件の得点_前"], e["別件の得点_前の幅"], e["取り消しの首位が相手_回ごと"], e["取り消しで引いた量_回ごと"], e["再依頼の時に引いた量"], e["再依頼の時に引いた首位が相手"]))
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=59, 混み=[0, 8], 事実の波は不変=True), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
