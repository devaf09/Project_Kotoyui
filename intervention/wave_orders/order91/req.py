# order91（#3248、predict.md の条件）。python req.py
import sys, json, numpy as np
for p in ("symwave", "clock", "_candidate_wavememory", "_candidate_relearn", "_candidate_sourced"): sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/" + p)
import kotoyui_symwave as S, kotoyui_relearn as R
D, NB, NT, SEEDS = 2048, 32, 16, (76, 77)
sym = lambda n: S.sym(n, D).astype(np.complex128)
XI, YI, S0 = NB, NB + 1, NB + 2 + 16     # 発信元の候補は S0 から 9 個（0=P、1=Q、2=R、ほか 6）
CONDS = ("1_自発の反復", "2_依頼の後の維持", "3_依頼だけ無回答", "4_依頼の後の撤回", "5_独立の第三者", "6_依頼も返答も無し")
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    REQ, ANS = sym("依頼#%s" % tg), sym("返答#%s" % tg); onm = [sym("ほかの名%d#%s" % (j, tg)) for j in range(8)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); X = sym("X%d#%s" % (q, tg)); Y = sym("Y%d#%s" % (q, tg))
        src = [sym("話者%d_%d#%s" % (i, q, tg)) for i in range(9)]
        cands = np.stack(th + [X, Y] + ut + src)
        for swap in (False, True):
            a, b = (1, 0) if swap else (0, 1)            # a = 聞く相手、b = もう片方
            va, vb = (YI, XI) if swap else (XI, YI)      # a が言った物、b が言った物
            for arm in ("従来", "別の波", "同じ波"):
                waves = {}
                for cond in CONDS:
                    F = R.LongMemory(sym("初期足#%s#%d" % (tg, q)), cands)
                    for j in range(NB): F.write_relearn(nm[j], th[j])
                    Ev = F if arm == "同じ波" else (R.LongMemory(sym("初期出来事#%s#%d" % (tg, q)), cands) if arm == "別の波" else None)
                    if Ev is not None:
                        for j in range(8): Ev.write_relearn(onm[j]*REQ, cands[S0 + 3 + (j % 6)])
                    bok = [int(np.argmax(F.read(nm[j]))) == j for j in range(NB)]
                    F.write_relearn(k*src[0], cands[XI]); F.write_relearn(k*src[1], cands[YI])
                    c = cond[0]
                    if c in "234" and Ev is not None: Ev.write_relearn(k*REQ, src[a])
                    if c == "1" or c == "2": F.write_relearn(k*src[a], cands[va])
                    if c == "4": F.write_relearn(k*src[a], cands[vb])
                    if c in "24" and Ev is not None: Ev.write_relearn(k*ANS, src[a])
                    if c == "5": F.write_relearn(k*src[2], cands[vb])
                    waves[cond] = F.Y.copy()
                    s = sum(F.read(k*src[i]) for i in range(3))
                    lab = "X" if int(np.argmax(s)) == XI else ("Y" if int(np.argmax(s)) == YI else "その他")
                    now = [int(np.argmax(F.read(nm[j]))) == j for j in range(NB)]
                    r = dict(種=sd, 対象=q, 交換=swap, 置き場=arm, 条件=cond, X=float(s[XI]), Y=float(s[YI]), 首位=lab, 聞いた相手の物=float(s[va]), もう片方の物=float(s[vb]),
                             喪失=sum(1 for i in range(NB) if bok[i] and not now[i]), 背景の元の正解=sum(bok))
                    if Ev is not None:
                        rq = Ev.read(k*REQ)[S0:S0+9]; an = Ev.read(k*ANS)[S0:S0+9]
                        r.update(依頼の首位=int(np.argmax(rq)), 依頼の首位の得点=float(rq.max()), 依頼_相手の得点=float(rq[a]), 返答の首位=int(np.argmax(an)), 返答の首位の得点=float(an.max()), 返答_相手の得点=float(an[a]), 相手=a,
                                 無関係な依頼の読めた数=sum(int(np.argmax(Ev.read(onm[j]*REQ)[S0:S0+9])) == 3 + (j % 6) for j in range(8)))
                    r["_w"] = F.Y.copy(); rows.append(r)
key = lambda r: (r["種"], r["対象"], r["交換"], r["条件"]); idx = {(key(r), r["置き場"]): r for r in rows}
Av = lambda v: round(float(np.mean(v)), 3); summ = {}
summ["事実の波の差の最大_従来対別の波"] = max(float(np.max(np.abs(idx[(key(r), "従来")]["_w"] - r["_w"]))) for r in rows if r["置き場"] == "別の波")
def same(c1, c2, arm): return max(float(np.max(np.abs(r["_w"] - idx[((r["種"], r["対象"], r["交換"], c2), arm)]["_w"]))) for r in rows if r["置き場"] == arm and r["条件"] == c1)
for arm in ("従来", "別の波", "同じ波"):
    summ["事実の波の差の最大_条件1対2_" + arm] = same(CONDS[0], CONDS[1], arm); summ["事実の波の差の最大_条件3対6_" + arm] = same(CONDS[2], CONDS[5], arm)
for arm in ("従来", "別の波", "同じ波"):
    for cond in CONDS:
        rr = [r for r in rows if r["置き場"] == arm and r["条件"] == cond]
        e = dict(分母=len(rr), 聞いた相手の物=Av([r["聞いた相手の物"] for r in rr]), もう片方の物=Av([r["もう片方の物"] for r in rr]),
                 首位_聞いた相手の物=sum(1 for r in rr if (r["首位"] == "X") == (not r["交換"]) and r["首位"] != "その他"), 首位_もう片方の物=sum(1 for r in rr if (r["首位"] == "Y") == (not r["交換"]) and r["首位"] != "その他"), 首位_その他=sum(1 for r in rr if r["首位"] == "その他"),
                 喪失="%d/%d" % (sum(r["喪失"] for r in rr), sum(r["背景の元の正解"] for r in rr)))
        if arm != "従来":
            e.update(依頼の相手を当てた=sum(1 for r in rr if r["依頼の首位"] == r["相手"] and r["依頼の首位の得点"] > 0.5), 依頼の首位の得点=[round(min(r["依頼の首位の得点"] for r in rr), 3), round(max(r["依頼の首位の得点"] for r in rr), 3)],
                     返答の人を当てた=sum(1 for r in rr if r["返答の首位"] == r["相手"] and r["返答の首位の得点"] > 0.5), 返答の首位の得点=[round(min(r["返答の首位の得点"] for r in rr), 3), round(max(r["返答の首位の得点"] for r in rr), 3)],
                     無関係な依頼="%d/%d" % (sum(r["無関係な依頼の読めた数"] for r in rr), 8*len(rr)))
            base = [idx[(key(r), "従来")] for r in rr]
            e.update(従来との得点の差の最大=round(max(max(abs(r["X"]-b["X"]), abs(r["Y"]-b["Y"])) for r, b in zip(rr, base)), 3), 従来と首位が同じ=sum(1 for r, b in zip(rr, base) if r["首位"] == b["首位"]))
        summ[arm + "｜" + cond] = e; print(arm, cond, e)
for k_, v in summ.items():
    if k_.startswith("事実の波"): print(k_, round(v, 6))
for r in rows: del r["_w"]
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 候補=59, 交換="P と Q", 保存の量={"従来": 2048, "別の波": 4096, "同じ波": 2048}), まとめ=summ, 行=rows), open("result.json", "w"), ensure_ascii=False, indent=1)
