"""自主（predict.md の条件）。python nowwave.py"""
import sys, json, random
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave"); sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/clock")
import kotoyui_symwave as S_, kotoyui_clock as C
H = "/mnt/project-files/kotoyui_results/order52/"
D = 2048; PS = C.primes(15); r3 = lambda x: round(float(x), 3)
near = lambda a, b: float(np.real(np.vdot(b, a))) / D
ck = lambda t: C.clock(t, PS, D)
def mk(names): return {w: S_.sym(w, D) for w in names}
class Mem:
    def __init__(self, sy, mode):
        self.sy, self.mode = sy, mode; self.S = np.zeros(D, np.complex64); self.W = np.zeros(D, np.complex64); self.log = []
    def expect(self, thing):
        x = self.S * np.conj(self.sy[thing]); return sum(near(x, self.sy[w]) * self.sy[w] for w in self.sy)
    def report(self, thing, place, t):
        self.W = self.W + self.sy[thing] * self.sy[place] * ck(t)
        if self.mode == "S":
            d = self.sy[place] - self.expect(thing); self.log.append(r3(float(np.sqrt(np.mean(np.abs(d) ** 2))))); self.S = self.S + self.sy[thing] * d
        else: self.S = self.S + self.sy[thing] * self.sy[place]
    def now(self, thing): x = self.S * np.conj(self.sy[thing]); return {w: near(x, self.sy[w]) for w in self.sy}
    def at(self, thing, t): x = self.W * np.conj(self.sy[thing]) * np.conj(ck(t)); return {w: near(x, self.sy[w]) for w in self.sy}
NAMES = ["物B", "物B'", "名A", "名A'"] + ["場所%d" % i for i in range(1, 7)] + ["余り%d" % i for i in range(14)]
sy = mk(NAMES)
SC = {"1回動かす": [("物B", "場所1", 1), ("物B'", "場所3", 1), ("物B", "場所2", 13)],
      "2回動かす": [("物B", "場所1", 1), ("物B'", "場所3", 1), ("物B", "場所2", 13), ("物B", "場所4", 15)],
      "動かして戻す": [("物B", "場所1", 1), ("物B'", "場所3", 1), ("物B", "場所2", 13), ("物B", "場所1", 15)]}
out = {}
for sn, reps in SC.items():
    o = {}; cur = [p for th, p, t in reps if th == "物B"][-1]; olds = sorted(set(p for th, p, t in reps if th == "物B") - {cur}); last = max(t for _, _, t in reps)
    for mode in ("S", "S0"):
        m = Mem(sy, mode)
        for th, p, t in reps: m.report(th, p, t)
        v = m.now("物B"); top = max(v, key=lambda w: v[w])
        o[mode] = dict(今の場所=r3(v[cur]), 昔の場所={p: r3(v[p]) for p in olds}, 首位=top, ほかの語の幅=[r3(min(x for w, x in v.items() if w not in [cur] + olds)), r3(max(x for w, x in v.items() if w not in [cur] + olds))], 置いたままの物=r3(m.now("物B'")["場所3"]))
        if mode == "S":
            o["食い違いの大きさ（報告の順）"] = m.log
            T = sy["名A"] * sy["物B"] + sy["名A'"] * sy["物B'"]; y = m.S * np.conj(T * np.conj(sy["名A"])); v2 = {w: near(y, sy[w]) for w in sy}
            o["2段（名Aから）"] = dict(今の場所=r3(v2[cur]), 昔の場所={p: r3(v2[p]) for p in olds}, 首位=max(v2, key=lambda w: v2[w]), ほかの語の最大=r3(max(x for w, x in v2.items() if w not in [cur] + olds)))
            o["Wを時刻1で読む"] = dict(場所1=r3(m.at("物B", 1)["場所1"]), 首位=max(m.at("物B", 1), key=lambda w: m.at("物B", 1)[w]))
            o["Wを問いの時刻で読む"] = {"間%d" % g: dict(今の場所=r3(m.at("物B", last + g)[cur]), 昔の場所の最大=r3(max(m.at("物B", last + g)[p] for p in olds)), 首位=max(m.at("物B", last + g), key=lambda w: m.at("物B", last + g)[w])) for g in (0, 1, 3, 10, 30)}
            m.report("物B", cur, last + 2); o["同じ報告の繰り返しの食い違い"] = m.log[-1]; v = m.now("物B"); o["繰り返しの後の今の場所"] = r3(v[cur])
    out[sn] = o
# 重ねた時
TH = ["物%d" % i for i in range(10)]; PL = ["場所%d" % i for i in range(8)]; sy2 = mk(TH + PL + ["余り%d" % i for i in range(14)]); rg = random.Random(0)
seq = []; cur = {}; hist = {th: [] for th in TH}; t = 0
for rnd in range(5):
    order = TH[:]; rg.shuffle(order)
    for th in order:
        t += 1; p = rg.choice([q for q in PL if q != cur.get(th)]); seq.append((th, p, t)); cur[th] = p; hist[th].append(p)
st = {}
for mode in ("S", "S0"):
    m = Mem(sy2, mode)
    for th, p, tt in seq: m.report(th, p, tt)
    ok = 0; cv = []; ov = []; oth = []
    for th in TH:
        v = m.now(th); ok += max(v, key=lambda w: v[w]) == cur[th]; cv.append(v[cur[th]]); ov += [v[p] for p in set(hist[th]) - {cur[th]}]; oth += [x for w, x in v.items() if w not in hist[th]]
    st[mode] = dict(首位が今の場所=[ok, len(TH)], 今の場所の幅=[r3(min(cv)), r3(max(cv))], 昔の場所の幅=[r3(min(ov)), r3(max(ov))], 行った事の無い語の幅=[r3(min(oth)), r3(max(oth))], 波の大きさ=r3(float(np.sqrt(np.mean(np.abs(m.S) ** 2)))))
    if mode == "S": st["食い違いの大きさ"] = dict(初めての報告の幅=[min(m.log[:10]), max(m.log[:10])], 動かした報告の幅=[min(m.log[10:]), max(m.log[10:])])
out["重ねた時（物10個×5回、報告50本）"] = st
json.dump(out, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, o in out.items():
    print("==", k)
    for a, b in o.items(): print("   ", a, json.dumps(b, ensure_ascii=False))
