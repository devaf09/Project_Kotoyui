"""#2939（predict.md の条件）。python rel.py"""
import sys, json, hashlib
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave"); sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/clock")
import kotoyui_symwave as S, kotoyui_clock as C
H = "/mnt/project-files/kotoyui_results/order63/"
D = 2048; PS = np.asarray(C.primes(15), np.float64); PER = PS[np.arange(D) % 15]; r3 = lambda x: round(float(x), 3)
ck = lambda t: np.exp(2j * np.pi * t / PER).astype(np.complex64); DAYS = list(range(1, 41)); CK = {d: ck(d) for d in range(-40, 81)}
near = lambda a, b: float(np.real(np.vdot(b, a))) / D
sy = lambda w, _c={}: _c.setdefault(w, S.sym(w, D))
FORMS = [["形0a", "形0b"], ["形1a", "形1b"], ["形2a", "形2b"]]; A, B = "日の語ア", "日の語イ"
def raw(name, f, dws): ws = ["名%d" % name] + FORMS[f] + list(dws); return sum(sy(w) for w in ws) / np.sqrt(len(ws))
TRAIN = [(nm, f, dw) for nm in range(4) for f in range(3) for dw in (A, B)]; MEAN = sum(raw(nm, f, [dw]) for nm, f, dw in TRAIN) / len(TRAIN)
key = lambda name, f, dws: (raw(name, f, dws) - MEAN).astype(np.complex64)
NOW0 = 13
def learn(ans):
    Ef = np.zeros(D, np.complex64); Er = np.zeros(D, np.complex64)
    for nm, f, dw in TRAIN:
        k = key(nm, f, [dw]); Ef = Ef + k * CK[ans[dw]]; Er = Er + k * CK[ans[dw]] * np.conj(CK[NOW0])
    return Ef.astype(np.complex64), Er.astype(np.complex64)
def prof(E, k, now=None):
    c = E * np.conj(k)
    if now is not None: c = c * CK[now]
    return np.array([near(c, CK[d]) for d in DAYS])
KINDS = {"ア": [A], "イ": [B], "両方": [A, B], "日の語なし": []}; NOWS = (13, 25, 20); OFF = {A: -12, B: 0}
def run(ans, empty=False):
    Ef, Er = learn(ans)
    if empty: Ef, Er = Ef * 0, Er * 0
    h0 = (hashlib.sha256(Ef.tobytes()).hexdigest(), hashlib.sha256(Er.tobytes()).hexdigest()); o = {}; shift_err = 0.0; same13 = 0.0
    for kn, dws in KINDS.items():
        for now in NOWS:
            a = {v: dict(ok=0, top=[], val=[], sec=[], pa=[], pb=[]) for v in ("固定", "相対")}
            for nm in range(4, 8):
                for f in range(3):
                    k = key(nm, f, dws); P = {"固定": prof(Ef, k), "相対": prof(Er, k, now)}
                    if now == 13: same13 = max(same13, float(np.max(np.abs(P["固定"] - P["相対"]))))
                    else:
                        p13 = prof(Er, k, 13); s = now - 13; shift_err = max(shift_err, float(np.max(np.abs(P["相対"][s:] - p13[:len(DAYS) - s]))))
                    for v, p in P.items():
                        top = DAYS[int(np.argmax(p))]; srt = np.sort(p)[::-1]; a[v]["top"].append(top); a[v]["val"].append(srt[0]); a[v]["sec"].append(srt[1])
                        a[v]["pa"].append(p[now - 12 - 1]); a[v]["pb"].append(p[now - 1])
                        if len(dws) == 1: a[v]["ok"] += int(top == now + OFF[dws[0]])
            rg = lambda xs: [r3(min(xs)), r3(max(xs))]
            o["%s・今%d" % (kn, now)] = {v: dict(首位の日が正答=(x["ok"] if len(dws) == 1 else None), 首位の日={d: x["top"].count(d) for d in sorted(set(x["top"]))}, 首位の値=rg(x["val"]), 次点=rg(x["sec"]), 今から12前の日の値=rg(x["pa"]), 今の日の値=rg(x["pb"])) for v, x in a.items()}
    h1 = (hashlib.sha256(Ef.tobytes()).hexdigest(), hashlib.sha256(Er.tobytes()).hexdigest())
    return dict(sha256が前後で一致=(h0 == h1), 今13での固定と相対の差の最大=float("%.2g" % same13), 相対の並びを今の差だけずらした物との差の最大=float("%.2g" % shift_err), 条件ごと=o)
res = dict(教えた通り=run({A: 1, B: 13}), 交換=run({A: 13, B: 1}), 経験なし=run({A: 1, B: 13}, empty=True), 日の核={g: r3(near(CK[g], CK[0])) for g in (1, 5, 7, 12)})
json.dump(res, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for wn in ("教えた通り", "交換", "経験なし"):
    r = res[wn]; print("####", wn, {k: v for k, v in r.items() if k != "条件ごと"})
    for k, v in r["条件ごと"].items():
        if wn == "教えた通り" or k.startswith(("ア", "イ")): print("  ", k, json.dumps(v, ensure_ascii=False))
print(res["日の核"])
