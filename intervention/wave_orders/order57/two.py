"""#2907（predict.md の条件）。python two.py"""
import json
import numpy as np
G = {}; exec(open("/mnt/project-files/kotoyui_results/order52/nowwave.py", encoding="utf-8").read().split("NAMES = [")[0], G)
mk, r3, ck, D = G["mk"], G["r3"], G["ck"], G["D"]
H = "/mnt/project-files/kotoyui_results/order57/"
NAMES = ["物B", "物B'", "物X"] + ["場所%d" % i for i in range(1, 7)] + ["余り%d" % i for i in range(15)]; sy = mk(NAMES)
T = 13; DS = list(range(-12, 13)); CK = {t: ck(t) for t in range(0, 27)}
def scan(W, thing): return {(w, dl): float(np.real(np.vdot(sy[w], W * np.conj(sy[thing]) * np.conj(CK[T + dl])))) / D for dl in DS for w in NAMES}
out = {}
for (d1, d2) in ((-6, 6), (-2, -1), (0, 0)):
    for kind, pls in (("違う場所", ("場所1", "場所2")), ("違う場所・逆", ("場所2", "場所1")), ("同じ場所", ("場所1", "場所1"))):
        W = sy["物B'"] * sy["場所3"] * CK[1] + sy["物B"] * sy[pls[0]] * CK[T + d1] + sy["物B"] * sy[pls[1]] * CK[T + d2]
        tb = scan(W, "物B"); rank = sorted(tb.items(), key=lambda kv: -kv[1]); truth = {(pls[0], d1), (pls[1], d2)}
        top2 = [k for k, _ in rank[:2]]; hit = len(truth & set(top2)); n = len(truth)
        def lab(k): return "報告" if k in truth else ("同じ語の裾" if any(k[0] == t_[0] for t_ in truth) else "別の語")
        prof = {p: {dl: r3(tb[(p, dl)]) for dl in range(min(d1, d2) - 2, max(d1, d2) + 3) if -12 <= dl <= 12} for p in sorted(set(pls))} if abs(d1 - d2) <= 1 else None
        fk = max(scan(W, "物X").values())
        out["%d と %d・%s" % (d1, d2, kind)] = dict(正解の組の数=n, 上位2組=[dict(語=k[0], δ=k[1], 値=r3(v), 種類=lab(k)) for k, v in rank[:2]], 上位2組で拾えた報告=[hit, n], 報告の値={"%s@%d" % k: r3(tb[k]) for k in sorted(truth)}, 三位=dict(語=rank[2][0][0], δ=rank[2][0][1], 値=r3(rank[2][1]), 種類=lab(rank[2][0])),
                                             報告でない組の最大=r3(max(v for k, v in tb.items() if k not in truth)), 別の語の最大=r3(max(v for k, v in tb.items() if lab(k) == "別の語")), 近くの値=prof, 報告の無い物の最大=r3(fk))
json.dump(out, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, o in out.items(): print("==", k, json.dumps(o, ensure_ascii=False))
