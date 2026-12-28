"""#2970 M1（predict.md の条件）。python m1.py"""
import sys, json, hashlib
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave")
import kotoyui_symwave as S
H_ = "/mnt/project-files/kotoyui_results/order66/"
D = 2048; r3 = lambda x: round(float(x), 3); F = lambda x: np.fft.fft(x, norm="ortho"); Fi = lambda x: np.fft.ifft(x, norm="ortho"); ZERO = [0]
def P(k):
    f = F(k); a = np.abs(f); z = a == 0; ZERO[0] += int(z.sum()); return np.where(z, 1.0, f / np.where(z, 1.0, a))
BIND = {"mul": lambda k, v: k * v, "conv": lambda k, v: Fi(P(k) * F(v))}
UNB = {"mul": lambda r, k: r * np.conj(k), "conv": lambda r, k: Fi(np.conj(P(k)) * F(r))}
REC = {"add": lambda Y, T: Y + T, "phase": lambda Y, T: Y * np.exp(1j * np.imag(T * np.conj(Y)))}
READ = {"diff": lambda Y, H: Y - H, "tangent": lambda Y, H: 1j * H * np.imag(Y * np.conj(H))}
WAYS = {"W01": ("mul", "add", "diff"), "W09": ("mul", "phase", "diff"), "W19": ("conv", "add", "diff"), "W27": ("conv", "phase", "diff"), "W31": ("conv", "phase", "tangent")}
NS = (1, 2, 4, 8); SEEDS = range(20, 28)
WORDS = ["名A", "名A2", "物B", "物B2"] + ["別の名%d" % i for i in range(1, 17)] + ["別の物%d" % i for i in range(1, 17)] + ["余り%d" % i for i in range(1, 12)]
agg = {}; sha_ok = True
for seed in SEEDS:
    sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in WORDS + ["初めの波H"]}; H = sy["初めの波H"]; h0 = hashlib.sha256(H.tobytes()).hexdigest()
    for wn, (b, rec, rd) in WAYS.items():
        bd = BIND[b]; TT = bd(sy["名A"], sy["物B"]) + bd(sy["名A2"], sy["物B2"]); TR = bd(sy["名A"], sy["物B2"]) + bd(sy["名A2"], sy["物B"])
        U = [bd(sy["別の名%d" % (2 * j - 1)], sy["別の物%d" % (2 * j - 1)]) + bd(sy["別の名%d" % (2 * j)], sy["別の物%d" % (2 * j)]) for j in range(1, 8)]
        for n in NS:
            for cn, seq in (("反復", [TT] * n), ("対照", [TT] + U[:n - 1])):
                Y = H.copy()
                for T in seq: Y = REC[rec](Y, T)
                for stage, Yc in (("訂正の前", Y), ("訂正の後", REC[rec](Y, TR))):
                    r = READ[rd](Yc, H)
                    for q, old, new in (("名A", "物B", "物B2"), ("名A2", "物B2", "物B")):
                        x = UNB[b](r, sy[q]); v = {w: float(np.real(np.vdot(sy[w], x))) / D for w in WORDS}; top = max(v, key=lambda w: v[w]); srt = sorted(v.values(), reverse=True)
                        a = agg.setdefault((wn, cn, n, stage), dict(new=0, old=0, other=0, tie=0, vn=[], vo=[], un=[]))
                        a["new" if top == new else "old" if top == old else "other"] += 1; a["tie"] += int(abs(srt[0] - srt[1]) < 1e-9); a["vn"].append(v[new]); a["vo"].append(v[old]); a["un"].append(max(v[w] for w in WORDS if w not in (old, new)))
    sha_ok &= (hashlib.sha256(H.tobytes()).hexdigest() == h0)
st = lambda xs: [r3(min(xs)), r3(np.mean(xs)), r3(max(xs))]
out = {}
for (wn, cn, n, stage), a in agg.items():
    out.setdefault(wn, {}).setdefault(stage, {})["%s n=%d" % (cn, n)] = dict(首位_新しい=a["new"], 首位_古い=a["old"], 首位_ほか=a["other"], 同点=a["tie"], 新しい答え=st(a["vn"]), 古い答え=st(a["vo"]), 新しい引く古い=r3(np.mean(a["vn"]) - np.mean(a["vo"])), 関係の無い語の最大=st(a["un"]))
res = dict(初期波Hのsha256が前後で一致=bool(sha_ok), 零に成った成分の数=ZERO[0], 種=list(SEEDS), 候補の数=len(WORDS), 方式=out)
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(res["初期波Hのsha256が前後で一致"], res["零に成った成分の数"])
for wn, o in out.items():
    print("####", wn)
    for k, v in o["訂正の後"].items(): print("  後", k, json.dumps(v, ensure_ascii=False))
    for k, v in o["訂正の前"].items():
        if k.startswith("反復"): print("  前", k, "古い（教えた答え）", v["古い答え"], "関係の無い語", v["関係の無い語の最大"])
