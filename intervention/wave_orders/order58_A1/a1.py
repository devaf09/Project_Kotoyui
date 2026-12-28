"""#2909 案 A1（predict.md の条件）。python a1.py"""
import json
import numpy as np
G = {}; exec(open("/mnt/project-files/kotoyui_results/order52/nowwave.py", encoding="utf-8").read().split("NAMES = [")[0], G)
Mem, mk, r3, D = G["Mem"], G["mk"], G["r3"], G["D"]
H = "/mnt/project-files/kotoyui_results/order58_A1/"
N = 16; PAIRS = [("物%d" % k, "場所%da" % k, "場所%db" % k) for k in range(N)]; BG = [("背景の物%d" % i, "背景の場所%d" % i) for i in range(4)]
NAMES = [w for t in PAIRS for w in t] + [w for t in BG for w in t] + ["言い換え%d" % k for k in range(N)]; sy = mk(NAMES)
DEV, CONF = list(range(8)), list(range(8, 16))
def delta(mode, k, ctx, cand):
    m = Mem(sy, mode)
    for th, pl in BG: m.report(th, pl, 1)
    x = PAIRS[k][0]; m.report(x, ctx, 1); b = m.S.copy(); m.report(x, cand, 2); return m.S - b
def coords(d, k, cand, how): return d if how == "生" else d * np.conj(sy[PAIRS[k][0]]) * np.conj(sy[cand])
cos = lambda a, b: float(np.real(np.vdot(b, a)) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
rms = lambda d: float(np.sqrt(np.mean(np.abs(d) ** 2)))
out = {}
for mode in ("S", "S0"):
    Dl = {(k, c, a): delta(mode, k, PAIRS[k][1 + c], PAIRS[k][1 + a]) for k in range(N) for c in (0, 1) for a in (0, 1)}
    o = {"大きさ": dict(一致の幅=[r3(min(rms(Dl[(k, c, c)]) for k in range(N) for c in (0, 1))), r3(max(rms(Dl[(k, c, c)]) for k in range(N) for c in (0, 1)))], 不一致の幅=[r3(min(rms(Dl[(k, c, 1 - c)]) for k in range(N) for c in (0, 1))), r3(max(rms(Dl[(k, c, 1 - c)]) for k in range(N) for c in (0, 1)))],
                     確認_両方の文脈で一致が小さい対=sum(1 for k in CONF if all(rms(Dl[(k, c, c)]) < rms(Dl[(k, c, 1 - c)]) - 1e-6 for c in (0, 1))), 確認_同点の対=sum(1 for k in CONF if all(abs(rms(Dl[(k, c, c)]) - rms(Dl[(k, c, 1 - c)])) <= 1e-6 for c in (0, 1))))}
    for how in ("生", "解いた座標"):
        U = {(k, c, a): coords(Dl[(k, c, a)], k, PAIRS[k][1 + a], how) for (k, c, a) in Dl}
        for vn, flip in (("向き", []), ("対応を半分崩した向き", [4, 5, 6, 7])):
            ma = [U[(k, c, (c if k not in flip else 1 - c))] for k in DEV for c in (0, 1)]; mi = [U[(k, c, (1 - c if k not in flip else c))] for k in DEV for c in (0, 1)]
            v = np.mean(ma, axis=0) - np.mean(mi, axis=0); diffs = []; both = tie = 0
            for k in CONF:
                d2 = [cos(U[(k, c, c)], v) - cos(U[(k, c, 1 - c)], v) for c in (0, 1)]; diffs += d2; both += all(x > 1e-9 for x in d2); tie += all(abs(x) <= 1e-9 for x in d2)
            dv = [cos(U[(k, c, c)], v) - cos(U[(k, c, 1 - c)], v) for k in DEV for c in (0, 1)]
            o["%s・%s" % (how, vn)] = dict(確認_両方の文脈で一致が上がる対=[both, len(CONF)], 確認_同点=tie, 確認_反応の差の幅=[r3(min(diffs)), r3(max(diffs))], 確認_一致の射影の幅=[r3(min(cos(U[(k, c, c)], v) for k in CONF for c in (0, 1))), r3(max(cos(U[(k, c, c)], v) for k in CONF for c in (0, 1)))],
                                           確認_不一致の射影の幅=[r3(min(cos(U[(k, c, 1 - c)], v) for k in CONF for c in (0, 1))), r3(max(cos(U[(k, c, 1 - c)], v) for k in CONF for c in (0, 1)))], 開発_反応の差の幅=[r3(min(dv)), r3(max(dv))], 向きの大きさ=r3(rms(v)))
    if mode == "S":
        pr = []
        for k in CONF:
            m = Mem(sy, "S")
            for th, pl in BG: m.report(th, pl, 1)
            m.report(PAIRS[k][0], PAIRS[k][1], 1); b = m.S.copy(); m.report(PAIRS[k][0], "言い換え%d" % k, 2); pr.append(rms(m.S - b))
        o["言い換え（別の記号で同じ事実）の時の大きさの幅"] = [r3(min(pr)), r3(max(pr))]
    out[{"S": "S（食い違いだけを書く）", "S0": "単純な足し算"}[mode]] = o
json.dump(out, open(H + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, o in out.items():
    print("==", k)
    for a, b in o.items(): print("   ", a, json.dumps(b, ensure_ascii=False))
