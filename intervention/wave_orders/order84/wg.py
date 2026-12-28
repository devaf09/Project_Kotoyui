# order84（#3119、predict.md の条件）。python wg.py
import numpy as np, json, hashlib
D, NC, TAU, G, TIN, TEND = 2048, 50, 8, 0.7, 160, 201
r3 = lambda x: round(float(x), 3)
def run(seed):
    rng = np.random.default_rng(seed)
    sym = lambda: np.exp(2j*np.pi*rng.random(D))
    C = np.array([sym() for _ in range(NC)]); A, B = C[0], C[1]
    sc = lambda y, v: float(np.real(np.vdot(v, y)))/D
    out = {}
    def inputs(kind):
        x = np.zeros((TEND, D), complex); cur = {}
        if kind in ("P1","P6","P7","P8"):
            for t in range(0, TIN, 8): x[t] += A
        if kind == "P2":
            for t in range(0, TIN, 9): x[t] += A
        if kind == "P3":
            for t in range(0, TIN, 16): x[t] += A
        if kind == "P4":
            for t in sorted(rng.choice(TIN, 20, replace=False)): x[t] += A
        if kind == "P5":
            for t in range(0, TIN, 8): cur[t] = sym(); x[t] += cur[t]
        if kind == "P6":
            for t in range(3, TIN, 8): x[t] += B
        if kind == "P7":
            for t in range(0, TIN, 8): x[t] += B
        if kind == "P8":
            for t in range(TIN): x[t] += sym()
        if kind == "P9": x[0] += A
        return x, cur
    for kind in ["P1","P2","P3","P4","P5","P6","P7","P8","P9"]:
        x, cur = inputs(kind); out[kind] = {}
        for name, r in (("反射なし", 0.0), ("同相", G), ("逆相", -G)):
            y = np.zeros((TEND, D), complex)
            for t in range(TEND):
                y[t] = x[t] + (r*y[t-TAU] if t >= TAU else 0)
            tr = dict(A=[r3(sc(y[t], A)) for t in range(TEND)], B=[r3(sc(y[t], B)) for t in range(TEND)],
                      ほかの最大=[r3(max(sc(y[t], c) for c in C[2:])) for t in range(TEND)],
                      大きさ=[r3(np.mean(abs(y[t])**2)) for t in range(TEND)])
            atimes = [t for t in range(TIN) if abs(sc(x[t], A)) > 0.5]
            last = [0] if kind == "P9" else (atimes[-5:] if atimes else sorted(cur)[-5:])
            s = dict(Aの時刻でのA=r3(np.mean([sc(y[t], A) for t in last])), Aの時刻でのB=r3(np.mean([sc(y[t], B) for t in last])),
                     Aの時刻でのほかの最大=r3(max(tr["ほかの最大"][t] for t in last)), Aの時刻での大きさ=r3(np.mean([tr["大きさ"][t] for t in last])),
                     全時刻の大きさの平均_後半=r3(np.mean(tr["大きさ"][80:TIN])))
            if kind == "P4": s["Aの全入力時刻でのAの平均"] = r3(np.mean([sc(y[t], A) for t in atimes])); s["同_最大"] = r3(max(sc(y[t], A) for t in atimes))
            if kind == "P5":
                ts = sorted(cur)[-5:]; s["その回の記号の得点"] = r3(np.mean([sc(y[t], cur[t]) for t in ts])); s["入力時刻の大きさ"] = r3(np.mean([tr["大きさ"][t] for t in ts]))
            if kind == "P6":
                bt = list(range(3, TIN, 8))[-5:]; s["Bの時刻でのB"] = r3(np.mean([sc(y[t], B) for t in bt])); s["Bの時刻でのA"] = r3(np.mean([sc(y[t], A) for t in bt]))
            if kind == "P9": s["8歩ごとのA"] = [tr["A"][8*k] for k in range(1, 6)]
            if kind in ("P1","P3","P8"):
                t0 = last[-1]; step = 16 if kind == "P3" else 8
                s["切った後のA"] = [tr["A"][t0+step*k] for k in range(1, 6) if t0+step*k < TEND]
            out[kind][name] = dict(まとめ=s, 列=tr)
    return out
res = {"種%d" % s: run(s) for s in (62, 63)}
json.dump(res, open("result.json", "w"), ensure_ascii=False)
for s in res:
    for k in res[s]:
        for n in res[s][k]: print(s, k, n, res[s][k][n]["まとめ"])
