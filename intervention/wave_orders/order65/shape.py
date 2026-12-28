"""#2947（predict.md の条件）。python shape.py"""
import sys, json
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave"); sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/clock")
import kotoyui_symwave as S, kotoyui_clock as C
H = "/mnt/project-files/kotoyui_results/order65/"
D = 2048; PS = np.asarray(C.primes(15), np.float64); PER = PS[np.arange(D) % 15]; r3 = lambda x: round(float(x), 3)
CK = {d: np.exp(2j * np.pi * d / PER).astype(np.complex64) for d in range(1, 41)}; DAYS = list(range(1, 41))
near = lambda a, b: float(np.real(np.vdot(b, a))) / D
KINDS = {"ア": ["日の語ア"], "イ": ["日の語イ"], "両方": ["日の語ア", "日の語イ"], "日の語なし": []}; ANS = {"日の語ア": 1, "日の語イ": 13}
SHAPES = {"元の形": lambda f: ["形%da" % f, "形%db" % f], "知らない形": lambda f: ["新形%da" % f, "新形%db" % f], "長い形": lambda f: ["形%da" % f, "形%db" % f] + ["足し%d_%d" % (f, i) for i in range(4)]}
agg = {s: {k: dict(s=[], d=[], ok=0, sign=0) for k in KINDS} for s in SHAPES}
for g in range(8):
    cache = {}; sy = lambda w: cache.setdefault(w, S.sym("%s@%d" % (w, g), D))
    wave = lambda ws: (sum(sy(w) for w in ws) / np.sqrt(len(ws))).astype(np.complex64)
    E = sum(wave(["名%d" % nm, "形%da" % f, "形%db" % f, dw]) * CK[ANS[dw]] for nm in range(4) for f in range(3) for dw in ANS)
    for sn, fw in SHAPES.items():
        for kn, dws in KINDS.items():
            a = agg[sn][kn]
            for nm in range(4, 8):
                for f in range(3):
                    c = E * np.conj(wave(["名%d" % nm] + fw(f) + dws)); p = {d: near(c, CK[d]) for d in DAYS}; top = max(DAYS, key=lambda d: p[d]); a["s"].append(p[1] + p[13]); a["d"].append(p[1] - p[13])
                    if len(dws) == 1: a["ok"] += int(top == ANS[dws[0]]); a["sign"] += int((p[1] - p[13] > 0) == (ANS[dws[0]] == 1))
st = lambda xs: [r3(min(xs)), r3(np.mean(xs)), r3(max(xs))]
res = {s: {k: dict(和=st(a["s"]), 差=st(a["d"]), 首位の日が正答=(a["ok"] if k in ("ア", "イ") else None), 差の向きが正しい=(a["sign"] if k in ("ア", "イ") else None)) for k, a in v.items()} for s, v in agg.items()}
rngs = {(s, k): (min(a["s"]), max(a["s"])) for s, v in agg.items() for k, a in v.items() if k != "イ"}; lab = lambda t: t[0] + "の" + ("単日" if t[1] == "ア" else t[1])
ov = [lab(x) + " と " + lab(y) for i, x in enumerate(rngs) for y in list(rngs)[i + 1:] if x[1] != y[1] and rngs[x][0] <= rngs[y][1] and rngs[y][0] <= rngs[x][1]]
res["和の幅が重なる組（種類が違う物だけ）"] = ov
json.dump(res, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s, v in res.items(): print("####", s, json.dumps(v, ensure_ascii=False))
