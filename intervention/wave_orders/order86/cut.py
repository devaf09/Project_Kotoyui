# order86（#3135、predict.md の条件）。python cut.py
import numpy as np, json
D, NC, DT = 2048, 50, 0.05
W1, W2 = 1.0, 0.25
CUTS = [int(round((100 + 0.9*i)/DT)) for i in range(32)]
r3 = lambda x: round(float(x), 3)
def run(seed, offs=(0.0,)):
    rng = np.random.default_rng(seed)
    P = 2*np.pi*rng.random((NC, D)); Cz = np.exp(1j*P)
    def obs(t1, t2):
        z1, z2 = np.exp(1j*t1), np.exp(1j*t2)
        s1 = abs(Cz.conj() @ z1)/D; s2 = abs(Cz.conj() @ z2)/D
        return dict(速_元A=r3(s1[0]), 速_相手B=r3(s1[1]), 速_ほか=r3(s1[2:].max()), 遅_元B=r3(s2[1]), 遅_相手A=r3(s2[0]), 遅_ほか=r3(s2[2:].max()),
                    層の間=r3(abs(np.vdot(z1, z2))/D))
    out = {}
    for off in offs:
        for K in (0.0, 0.3, 0.5):
            t1, t2 = P[0].copy(), P[1] + off; rows = []
            for n in range(CUTS[-1] + 1):
                if n in CUTS:
                    a, b = t1.copy(), t2.copy(); o0 = obs(a, b)
                    for _ in range(1000): a, b = a + DT*W1, b + DT*W2   # 切った後、時間 50
                    o1 = obs(a, b)
                    rows.append(dict(切る時刻=r3(n*DT), 直後=o0, 時間50後=o1, 差の最大=r3(max(abs(o0[k]-o1[k]) for k in o0))))
                t1, t2 = t1 + DT*(W1 + K*np.sin(t2 - t1)), t2 + DT*(W2 + K*np.sin(t1 - t2))
            keys = list(rows[0]["直後"])
            rng_ = {k: [min(r["直後"][k] for r in rows), max(r["直後"][k] for r in rows)] for k in keys}
            b = [r["直後"]["速_相手B"] for r in rows]
            peaks = [rows[i]["切る時刻"] for i in range(1, 31) if b[i] >= b[i-1] and b[i] > b[i+1]]
            out["ずれ%.2f_K%.1f" % (off, K)] = dict(幅=rng_, 山の時刻=peaks, 切った後の差の最大=max(r["差の最大"] for r in rows),
                両方向の差の最大=r3(max(abs(r["直後"]["速_相手B"]-r["直後"]["遅_相手A"]) for r in rows)), 相手の列=b, 行=rows)
    return out
res = {"種66": run(66, (0.0, np.pi/2, np.pi, 3*np.pi/2)), "種67": run(67)}
b0 = res["種66"]["ずれ0.00_K0.3"]["相手の列"]
res["種66"]["ずれの間の各時刻の差の最大_K0.3"] = {k: r3(max(abs(x-y) for x, y in zip(b0, res["種66"][k]["相手の列"]))) for k in res["種66"] if k.endswith("K0.3") and k.startswith("ずれ")}
json.dump(res, open("result.json", "w"), ensure_ascii=False)
for s in res:
    for k, v in res[s].items():
        if isinstance(v, dict) and "幅" in v: print(s, k, v["幅"], "山", v["山の時刻"], "切後差", v["切った後の差の最大"], "両方向差", v["両方向の差の最大"])
        else: print(s, k, v)
print("K0.3 相手の列 種66", b0); print("種67", res["種67"]["ずれ0.00_K0.3"]["相手の列"])
