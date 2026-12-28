"""#2889（predict.md の条件）。python limit.py"""
import json
G = {}; exec(open("/mnt/project-files/kotoyui_results/order52/nowwave.py", encoding="utf-8").read().split("NAMES = [")[0], G)  # 道具の定義（Mem、記号、刻み）だけを読む
Mem, mk, r3 = G["Mem"], G["mk"], G["r3"]
H = "/mnt/project-files/kotoyui_results/order53/"
NAMES = ["物B", "物B'"] + ["場所%d" % i for i in range(1, 7)] + ["余り%d" % i for i in range(16)]; sy = mk(NAMES)
SC = {"移動・順": [("場所1", 1), ("場所2", 13)], "移動・逆": [("場所2", 13), ("場所1", 1)], "相反・ア": [("場所1", 13), ("場所2", 13)], "相反・イ": [("場所2", 13), ("場所1", 13)], "再報告": [("場所2", 1), ("場所2", 13)]}
out = {}
for sn, reps in SC.items():
    m = Mem(sy, "S"); m.report("物B'", "場所3", 1); m.report("物B", reps[0][0], reps[0][1])
    b = m.now("物B"); ob = m.now("物B'")["場所3"]
    m.report("物B", reps[1][0], reps[1][1])
    a = m.now("物B"); oa = m.now("物B'")["場所3"]; top = max(a, key=lambda w: a[w])
    o = dict(届いた順=["%s（時刻 %d）" % r for r in reps], 二本目の食い違い=m.log[-1], 一本目の食い違い=m.log[-2],
             S_更新の前=dict(場所1=r3(b["場所1"]), 場所2=r3(b["場所2"])), S_更新の後=dict(場所1=r3(a["場所1"]), 場所2=r3(a["場所2"])), S_首位=top, S_ほかの語の最大=r3(max(x for w, x in a.items() if w not in ("場所1", "場所2"))),
             置いたままの物_前後=[r3(ob), r3(oa)])
    for t in (1, 13):
        v = m.at("物B", t); o["W_時刻%d" % t] = dict(場所1=r3(v["場所1"]), 場所2=r3(v["場所2"]), ほかの語の最大=r3(max(x for w, x in v.items() if w not in ("場所1", "場所2"))))
    out[sn] = o
json.dump(out, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, o in out.items(): print("==", k, json.dumps(o, ensure_ascii=False))
