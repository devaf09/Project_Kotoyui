"""#2903（predict.md の条件）。python far.py"""
import json
import numpy as np
G = {}; exec(open("/mnt/project-files/kotoyui_results/order52/nowwave.py", encoding="utf-8").read().split("NAMES = [")[0], G)
mk, r3, ck, D, PS = G["mk"], G["r3"], G["ck"], G["D"], G["PS"]
H = "/mnt/project-files/kotoyui_results/order56/"
NAMES = ["物B", "物B'", "物X"] + ["場所%d" % i for i in range(1, 7)] + ["余り%d" % i for i in range(15)]; sy = mk(NAMES)
T = 65; DS = list(range(-64, 65)); per = np.asarray(PS, np.float64)[np.arange(D) % len(PS)]
cz = lambda x, w: complex(np.vdot(sy[w], x)) / D
rows = []
for d in DS:
    th_i = float(np.mean(np.sin(2 * np.pi * d / per))); th_r = float(np.mean(np.cos(2 * np.pi * d / per)))
    W = sy["物B'"] * sy["場所3"] * ck(1) + sy["物B"] * sy["場所1"] * ck(T + d)
    x = W * np.conj(sy["物B"]) * np.conj(ck(T)); z = {w: cz(x, w) for w in NAMES}; zi = z["場所1"].imag
    topi = max(z, key=lambda w: abs(z[w].imag)); xx = W * np.conj(sy["物X"]) * np.conj(ck(T))
    rows.append(dict(差=d, 理論の虚部=r3(th_i), 実測の虚部=r3(zi), 理論の実部=r3(th_r), 実測の実部=r3(z["場所1"].real), 絶対値=r3(abs(z["場所1"])), 理論の符号が合う=(None if d == 0 else bool(np.sign(th_i) == np.sign(d))), 実測の符号が合う=(None if d == 0 else bool(np.sign(zi) == np.sign(d))),
                     虚部の絶対値が最大の語=topi, 最大の語が先の場所=(topi == "場所1"), ほかの語の虚部の最大=r3(max(abs(v.imag) for w, v in z.items() if w != "場所1")), 報告の無い物の虚部の最大=r3(max(abs(cz(xx, w).imag) for w in NAMES)), 報告の無い物の絶対値の最大=r3(max(abs(cz(xx, w)) for w in NAMES))))
nz = [r for r in rows if r["差"] != 0]; pos = [r for r in nz if r["差"] > 0]; neg = [r for r in nz if r["差"] < 0][::-1]
def runs(rs, key):
    out, cur = [], None
    for r in rs:
        if cur and cur[0] == r[key]: cur[2] = abs(r["差"])
        else: cur = [r[key], abs(r["差"]), abs(r["差"])]; out.append(cur)
    return [("合う" if a else "外れ", b, c) for a, b, c in out]
out = dict(まとめ=dict(理論_符号が合う=[sum(1 for r in nz if r["理論の符号が合う"]), len(nz)], 実測_符号が合う=[sum(1 for r in nz if r["実測の符号が合う"]), len(nz)],
    実測_初めて外れる差=dict(後=next((r["差"] for r in pos if not r["実測の符号が合う"]), None), 前=next((r["差"] for r in neg if not r["実測の符号が合う"]), None)), 理論_初めて外れる差=next((r["差"] for r in pos if not r["理論の符号が合う"]), None),
    実測_後の側の区切り=runs(pos, "実測の符号が合う"), 実測_前の側の区切り=runs(neg, "実測の符号が合う"), 理論_後の側の区切り=runs(pos, "理論の符号が合う"),
    理論と実測の符号が食い違う差=[r["差"] for r in nz if r["理論の符号が合う"] != r["実測の符号が合う"]], 理論と実測の虚部の差の最大=r3(max(abs(r["理論の虚部"] - r["実測の虚部"]) for r in rows)),
    最大の語が先の場所=[sum(1 for r in rows if r["最大の語が先の場所"]), len(rows)], 最大の語が外れた差=[r["差"] for r in rows if not r["最大の語が先の場所"]], 最大の語が外れた所の理論の虚部の絶対値の最大=r3(max([abs(r["理論の虚部"]) for r in rows if not r["最大の語が先の場所"]] or [0])),
    差0=dict(理論の虚部=rows[64]["理論の虚部"], 実測の虚部=rows[64]["実測の虚部"], 実測の実部=rows[64]["実測の実部"]), 報告の無い物_虚部の最大の幅=[min(r["報告の無い物の虚部の最大"] for r in rows), max(r["報告の無い物の虚部の最大"] for r in rows)], 報告の無い物_絶対値の最大の幅=[min(r["報告の無い物の絶対値の最大"] for r in rows), max(r["報告の無い物の絶対値の最大"] for r in rows)],
    先の場所の絶対値の幅=[min(r["絶対値"] for r in nz), max(r["絶対値"] for r in nz)], 先の場所の絶対値が0_2未満の差=[r["差"] for r in nz if r["絶対値"] < 0.2]), 差ごと=rows)
json.dump(out, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for a, b in out["まとめ"].items(): print(a, json.dumps(b, ensure_ascii=False))
print([(r["差"], r["理論の虚部"], r["実測の虚部"]) for r in rows if 12 <= r["差"] <= 40])
