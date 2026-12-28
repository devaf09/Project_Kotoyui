"""#2943（predict.md の条件）。python mean.py"""
import sys, json
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave"); sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/clock")
import kotoyui_symwave as S, kotoyui_clock as C
H = "/mnt/project-files/kotoyui_results/order64/"
D = 2048; PS = np.asarray(C.primes(15), np.float64); PER = PS[np.arange(D) % 15]; r3 = lambda x: round(float(x), 3)
CK = {d: np.exp(2j * np.pi * d / PER).astype(np.complex64) for d in range(1, 41)}; DAYS = list(range(1, 41))
near = lambda a, b: float(np.real(np.vdot(b, a))) / D
KINDS = {"ア": ["日の語ア"], "イ": ["日の語イ"], "両方": ["日の語ア", "日の語イ"], "日の語なし": [], "関係の無い語2つ": ["別の語1", "別の語2"]}; ANS = {"日の語ア": 1, "日の語イ": 13}
agg = {m: {k: dict(s=[], d=[], v1=[], v13=[], top=[], ok=0, sign=0) for k in KINDS} for m in ("平均を引く", "平均を引かない")}
for g in range(8):
    cache = {}; sy = lambda w: cache.setdefault(w, S.sym("%s@%d" % (w, g), D))
    def raw(name, f, dws): ws = ["名%d" % name, "形%da" % f, "形%db" % f] + list(dws); return sum(sy(w) for w in ws) / np.sqrt(len(ws))
    TRAIN = [(nm, f, dw) for nm in range(4) for f in range(3) for dw in ANS]; MEAN = sum(raw(nm, f, [dw]) for nm, f, dw in TRAIN) / len(TRAIN)
    for m, mu in (("平均を引く", MEAN), ("平均を引かない", 0 * MEAN)):
        key = lambda name, f, dws: (raw(name, f, dws) - mu).astype(np.complex64)
        E = sum(key(nm, f, [dw]) * CK[ANS[dw]] for nm, f, dw in TRAIN)
        for kn, dws in KINDS.items():
            a = agg[m][kn]
            for nm in range(4, 8):
                for f in range(3):
                    c = E * np.conj(key(nm, f, dws)); p = {d: near(c, CK[d]) for d in DAYS}; top = max(DAYS, key=lambda d: p[d])
                    a["s"].append(p[1] + p[13]); a["d"].append(p[1] - p[13]); a["v1"].append(p[1]); a["v13"].append(p[13]); a["top"].append(top)
                    if len(dws) == 1 and dws[0] in ANS: a["ok"] += int(top == ANS[dws[0]]); a["sign"] += int((p[1] - p[13] > 0) == (ANS[dws[0]] == 1))
st = lambda xs: dict(最小=r3(min(xs)), 平均=r3(np.mean(xs)), 最大=r3(max(xs)))
res = {m: {k: dict(和=st(a["s"]), 差=st(a["d"]), 日1の反応=st(a["v1"]), 日13の反応=st(a["v13"]), 首位の日が1か13=sum(1 for t in a["top"] if t in (1, 13)), 首位の日が1=a["top"].count(1), 首位の日が13=a["top"].count(13), 首位の日が正答=(a["ok"] if k in ("ア", "イ") else None), 差の向きが正しい=(a["sign"] if k in ("ア", "イ") else None), 問いの数=len(a["s"])) for k, a in v.items()} for m, v in agg.items()}
json.dump(res, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for m, v in res.items():
    print("####", m)
    for k, o in v.items(): print("  ", k, json.dumps(o, ensure_ascii=False))
