# order85（#3119、predict.md の条件）。python metro.py
import numpy as np, json
D, NC, DT, N, NCUT = 2048, 50, 0.05, 4000, 3000
W1, W2, OM = 1.0, 0.25, 0.6
r3 = lambda x: round(float(x), 3)
def run(seed):
    rng = np.random.default_rng(seed)
    P = 2*np.pi*rng.random((NC, D)); Cz = np.exp(1j*P)
    A, B, C = P[0], P[1], P[2]
    sc = lambda th, k: abs(np.vdot(Cz[k], np.exp(1j*th)))/D
    def obs(t1, t2):
        z1, z2 = np.exp(1j*t1), np.exp(1j*t2)
        s1 = abs(Cz.conj() @ z1)/D; s2 = abs(Cz.conj() @ z2)/D
        return dict(r=r3(abs(np.mean(z1*z2.conj()))), 速A=r3(s1[0]), 速B=r3(s1[1]), 速C=r3(s1[2]), 速ほか=r3(s1[3:].max()),
                    遅A=r3(s2[0]), 遅B=r3(s2[1]), 遅C=r3(s2[2]), 遅ほか=r3(s2[3:].max()), 層の間=r3(abs(np.vdot(z1, z2))/D))
    def sim(K=0.0, F=0.0, content=False, shuffle=False):
        t1, t2 = A.copy(), B.copy(); tr = []
        ph = C if content else 0.0
        for n in range(N):
            on = n < NCUT; t = n*DT
            k = K if on else 0.0; f = F if on else 0.0
            if shuffle and on:
                a = t2[rng.permutation(D)]; b = t1[rng.permutation(D)]
            else: a, b = t2, t1
            d1 = W1 + k*np.sin(a - t1) + f*np.sin(OM*t + ph - t1)
            d2 = W2 + k*np.sin(b - t2) + f*np.sin(OM*t + ph - t2)
            t1, t2 = t1 + DT*d1, t2 + DT*d2
            if n % 20 == 19: tr.append(obs(t1, t2))
        ic = NCUT//20
        mean = lambda key, lo, hi: r3(np.mean([x[key] for x in tr[lo:hi]]))
        keys = list(tr[0])
        return dict(切る前の平均_時間100から150={k_: mean(k_, 100, ic) for k_ in keys}, 切る直前=tr[ic-1], 切った直後=tr[ic], 終わり=tr[-1],
                    切る前のrの幅=[min(x["r"] for x in tr[100:ic]), max(x["r"] for x in tr[100:ic])],
                    切る前の速Aの幅=[min(x["速A"] for x in tr[100:ic]), max(x["速A"] for x in tr[100:ic])], 列=tr)
    out = {"M0": sim()}
    for K in (0.1, 0.3, 0.5, 1.0): out["M1_K%.1f" % K] = sim(K=K)
    out["M2_F1.0"] = sim(F=1.0); out["M2w_F0.2"] = sim(F=0.2); out["M3_内容C"] = sim(F=1.0, content=True)
    out["M4_K0.3_F1.0"] = sim(K=0.3, F=1.0); out["M1s_K0.5_崩す"] = sim(K=0.5, shuffle=True)
    return out
res = {"種%d" % s: run(s) for s in (64, 65)}
json.dump(res, open("result.json", "w"), ensure_ascii=False)
for s in res:
    for k, v in res[s].items():
        print(s, k, "平均", v["切る前の平均_時間100から150"], "r幅", v["切る前のrの幅"], "速A幅", v["切る前の速Aの幅"]); print("   終わり", v["終わり"])
