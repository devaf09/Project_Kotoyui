"""#2898（predict.md の条件）。python imag.py"""
import json
import numpy as np
G = {}; exec(open("/mnt/project-files/kotoyui_results/order52/nowwave.py", encoding="utf-8").read().split("NAMES = [")[0], G)
mk, r3, ck, D = G["mk"], G["r3"], G["ck"], G["D"]
H = "/mnt/project-files/kotoyui_results/order55/"
NAMES = ["物B", "物B'", "物X"] + ["場所%d" % i for i in range(1, 7)] + ["余り%d" % i for i in range(15)]; sy = mk(NAMES)
T = 13; DS = list(range(-12, 13)); CK = {t: ck(t) for t in range(-12, 40)}
cz = lambda x, w: complex(np.vdot(sy[w], x)) / D
rows = []; fake = []
for d in DS:
    tp = T + d
    W = sy["物B'"] * sy["場所3"] * CK[1] + sy["物B"] * sy["場所1"] * CK[tp]
    x = W * np.conj(sy["物B"]) * np.conj(CK[T]); z = cz(x, "場所1"); zo = {w: cz(x, w) for w in NAMES if w != "場所1"}
    best = (-9, None, None); second = -9
    for dl in DS:
        xs = W * np.conj(sy["物B"]) * np.conj(CK[T + dl])
        for w in NAMES:
            v = cz(xs, w).real
            if v > best[0]: best = (v, w, dl)
    for dl in DS:
        xs = W * np.conj(sy["物B"]) * np.conj(CK[T + dl])
        for w in NAMES:
            if w != best[1]: second = max(second, cz(xs, w).real)
    side = max(cz(W * np.conj(sy["物B"]) * np.conj(CK[T + dl]), best[1]).real for dl in DS if abs(dl - best[2]) >= 2)
    fk = max(cz(W * np.conj(sy["物X"]) * np.conj(CK[T + dl]), w).real for dl in DS for w in NAMES); fake.append(fk)
    rows.append(dict(差=d, 実部=r3(z.real), 虚部=r3(z.imag), 虚部の符号が差と合う=(None if d == 0 else bool(np.sign(z.imag) == np.sign(d))), ほかの語の虚部の絶対値の最大=r3(max(abs(v.imag) for v in zo.values())), ほかの語の実部の絶対値の最大=r3(max(abs(v.real) for v in zo.values())),
                     走査の最大=r3(best[0]), 最大の語=best[1], 最大のずれ=best[2], ずれが差と合う=(best[2] == d), 次点_別の語=r3(second), 同じ語の別の山_2以上離れた所=r3(side), 報告の無い物の走査の最大=r3(fk)))
nz = [r for r in rows if r["差"] != 0]
out = dict(まとめ=dict(虚部の符号が差と合う=[sum(1 for r in nz if r["虚部の符号が差と合う"]), len(nz)], 合わない差=[r["差"] for r in nz if not r["虚部の符号が差と合う"]], 虚部の絶対値の幅=[r3(min(abs(r["虚部"]) for r in nz)), r3(max(abs(r["虚部"]) for r in nz))], ほかの語の虚部の最大=r3(max(r["ほかの語の虚部の絶対値の最大"] for r in rows)),
                   走査_最大の語が先の場所=[sum(1 for r in rows if r["最大の語"] == "場所1"), len(rows)], 走査_ずれが差と合う=[sum(1 for r in rows if r["ずれが差と合う"]), len(rows)], 走査の最大の幅=[min(r["走査の最大"] for r in rows), max(r["走査の最大"] for r in rows)], 次点の幅=[min(r["次点_別の語"] for r in rows), max(r["次点_別の語"] for r in rows)],
                   同じ語の別の山の幅=[min(r["同じ語の別の山_2以上離れた所"] for r in rows), max(r["同じ語の別の山_2以上離れた所"] for r in rows)], 報告の無い物の走査の最大の幅=[r3(min(fake)), r3(max(fake))]), 差ごと=rows)
json.dump(out, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["まとめ"], ensure_ascii=False, indent=1))
print([(r["差"], r["実部"], r["虚部"]) for r in rows])
