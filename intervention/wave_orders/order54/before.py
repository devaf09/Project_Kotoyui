"""#2894（predict.md の条件）。python before.py"""
import json
G = {}; exec(open("/mnt/project-files/kotoyui_results/order52/nowwave.py", encoding="utf-8").read().split("NAMES = [")[0], G)
Mem, mk, r3, C, PS, D = G["Mem"], G["mk"], G["r3"], G["C"], G["PS"], G["D"]
H = "/mnt/project-files/kotoyui_results/order54/"
NAMES = ["物B", "物B'"] + ["場所%d" % i for i in range(1, 7)] + ["余り%d" % i for i in range(16)]; sy = mk(NAMES)
out = {}
for d in (12, 1):
    a, b = 1, 1 + d
    SC = {"移動・順": [("場所1", a), ("場所2", b)], "移動・逆": [("場所2", b), ("場所1", a)], "相反・ア": [("場所1", b), ("場所2", b)], "相反・イ": [("場所2", b), ("場所1", b)], "別の時刻の再報告": [("場所2", a), ("場所2", b)], "同じ時刻の再報告": [("場所2", b), ("場所2", b)]}
    o = {"刻みの近さ": r3(C.clock_near(a, b, PS, D))}
    for sn, reps in SC.items():
        m = Mem(sy, "S"); m.report("物B'", "場所3", 1); m.report("物B", reps[0][0], reps[0][1])
        v = m.at("物B", reps[1][1]); prior, inc = reps[0][0], reps[1][0]; top = max(v, key=lambda w: v[w])
        m.report("物B", reps[1][0], reps[1][1])
        o[sn] = dict(先の場所=r3(v[prior]), 今回の場所=r3(v[inc]), 首位=("先の場所" if top == prior else "今回の場所" if top == inc else top), ほかの語の最大=r3(max(x for w, x in v.items() if w not in (prior, inc))), ほかの語の最小=r3(min(x for w, x in v.items() if w not in (prior, inc))), Sの食い違い=m.log[-1])
    out["時刻の差 %d" % d] = o
json.dump(out, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, o in out.items():
    print("==", k)
    for a_, b_ in o.items(): print("   ", a_, json.dumps(b_, ensure_ascii=False))
