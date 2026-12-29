# order93（#3266、predict.md の条件）。python pending.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS, EPS = 2048, 32, 16, (80, 81), 1e-9
sym = lambda n: S.sym(n, D).astype(np.complex128)
XI, YI, S0 = NB, NB + 1, NB + 2 + 16
SCENES = ("A_未返答", "B_返答済み", "B2_返答の再掲", "C_無依頼", "D_別件だけ", "E_この名はa_別件はb")
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    REQ, ANS = sym("依頼#%s" % tg), sym("返答#%s" % tg); onm = [sym("ほかの名%d#%s" % (j, tg)) for j in range(8)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); k2 = sym("別件の名%d#%s" % (q, tg)); X = sym("X%d#%s" % (q, tg)); Y = sym("Y%d#%s" % (q, tg))
        src = [sym("話者%d_%d#%s" % (i, q, tg)) for i in range(9)]; cands = np.stack(th + [X, Y] + ut + src)
        for swap in (False, True):
            a, b = (1, 0) if swap else (0, 1); va, vb = (YI, XI) if swap else (XI, YI)
            for crowd in (0, 8):
                for sc in SCENES:
                    F = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
                    for j in range(NB): F.write_relearn(nm[j], th[j])
                    F.write_relearn(k*src[0], cands[XI]); F.write_relearn(k*src[1], cands[YI])
                    nrep = {"B_返答済み": 1, "B2_返答の再掲": 2}.get(sc, 0)
                    if nrep: F.write_relearn(k*src[a], cands[va])
                    f0 = F.Y.copy()
                    H = R.LongMemory(sym("初期出来事#%s#%d" % (tg, q)), cands); P1 = R.LongMemory(sym("初期板#%s#%d" % (tg, q)), cands); P2 = R.LongMemory(sym("初期板#%s#%d" % (tg, q)), cands)
                    for M in (H, P1, P2):
                        for j in range(crowd): M.write_relearn(onm[j]*REQ, cands[S0 + 3 + (j % 6)])
                        if sc[0] in "ABE": M.write_relearn(k*REQ, src[a])
                        if sc[0] == "D": M.write_relearn(k2*REQ, src[a])
                        if sc[0] == "E": M.write_relearn(k2*REQ, src[b])
                    bg0 = sum(int(np.argmax(P1.read(onm[j]*REQ)) == S0 + 3 + (j % 6)) for j in range(crowd))
                    rd = []
                    for _ in range(nrep):
                        H.write_relearn(k*ANS, src[a])
                        P1.Y = P1.Y - k*REQ*src[a]
                        s = P2.read(k*REQ); j = int(np.argmax(s)); rd.append((j == S0 + a, float(s[j]))); P2.Y = P2.Y - k*REQ*s[j]*cands[j]
                    un = lambda M, r: np.conj(k*r)*(M.Y - M.H)
                    forms = {"新1_板_外から指定して取り消す": (un(P1, REQ), P1), "新2_板_読んだ首位を引く": (un(P2, REQ), P2), "既存_主_差": (un(H, REQ) - un(H, ANS), H), "既存_依頼だけ": (un(H, REQ), H), "上限_人が選ぶ": (src[a], None)}
                    for fname, (w, M) in forms.items():
                        s = F.read(k*w); live = np.max(np.abs(s)) > EPS; top = int(np.argmax(s)) if live else -1; ds = R.scores(w, cands)[S0:S0+9]
                        bg = sum(int(np.argmax(M.read(onm[j]*REQ)) == S0 + 3 + (j % 6)) for j in range(crowd)) if M is not None else crowd
                        rows.append(dict(種=sd, 対象=q, 交換=swap, 混み=crowd, 場面=sc, 形=fname, 相手の発言=float(s[va]), もう片方の発言=float(s[vb]), ほかの最大=float(np.delete(s, [XI, YI]).max()), 全部の最大=float(s.max()),
                                         首位=("相手の発言" if top == va else "もう片方の発言" if top == vb else "無し" if top < 0 else "その他"), 問いの波の大きさ=float(np.mean(np.abs(w)**2)), 板の中の相手=float(ds[a]),
                                         背景の読み戻し=bg, 背景の読み戻し_前=bg0, 読んだ首位が相手=[x[0] for x in rd] if fname.startswith("新2") else None, 引いた量=[x[1] for x in rd] if fname.startswith("新2") else None))
                    assert np.array_equal(f0, F.Y)
Av = lambda v: round(float(np.mean(v)), 3); rg = lambda v: [round(float(min(v)), 3), round(float(max(v)), 3)]
summ = {}
for crowd in (0, 8):
    for fname in ("新1_板_外から指定して取り消す", "新2_板_読んだ首位を引く", "既存_主_差", "既存_依頼だけ", "上限_人が選ぶ"):
        for sc in SCENES:
            rr = [r for r in rows if r["混み"] == crowd and r["形"] == fname and r["場面"] == sc]
            e = dict(分母=len(rr), 相手の発言=Av([r["相手の発言"] for r in rr]), 相手の発言の幅=rg([r["相手の発言"] for r in rr]), ほかの最大の幅=rg([r["ほかの最大"] for r in rr]), 全部の最大=Av([r["全部の最大"] for r in rr]), 全部の最大の幅=rg([r["全部の最大"] for r in rr]),
                     首位={x: sum(1 for r in rr if r["首位"] == x) for x in ("相手の発言", "もう片方の発言", "その他", "無し")}, 問いの波の大きさ=Av([r["問いの波の大きさ"] for r in rr]), 板の中の相手=Av([r["板の中の相手"] for r in rr]), 板の中の相手の幅=rg([r["板の中の相手"] for r in rr]),
                     背景の読み戻し="%d/%d" % (sum(r["背景の読み戻し"] for r in rr), crowd*len(rr)), 背景の読み戻し_前="%d/%d" % (sum(r["背景の読み戻し_前"] for r in rr), crowd*len(rr)))
            if fname.startswith("新2") and sc[0] == "B":
                e["読んだ首位が相手_回ごと"] = [sum(1 for r in rr if r["読んだ首位が相手"][i]) for i in range(len(rr[0]["読んだ首位が相手"]))]; e["引いた量_回ごと"] = [rg([r["引いた量"][i] for r in rr]) for i in range(len(rr[0]["引いた量"]))]
            summ["混み%d｜%s｜%s" % (crowd, fname, sc)] = e
            print("混み%d" % crowd, fname, sc, "相手%.2f%s ほか最大%s 全最大%.2f%s 首位%s 大きさ%.2f 板の相手%.2f%s 背景%s(前%s)" % (e["相手の発言"], e["相手の発言の幅"], e["ほかの最大の幅"], e["全部の最大"], e["全部の最大の幅"], list(e["首位"].values()), e["問いの波の大きさ"], e["板の中の相手"], e["板の中の相手の幅"], e["背景の読み戻し"], e["背景の読み戻し_前"]), e.get("読んだ首位が相手_回ごと", ""), e.get("引いた量_回ごと", ""))
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=59, 混み=[0, 8], 事実の波は不変=True, 成分=dict(板=D, 履歴=D, 事実=D)), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
