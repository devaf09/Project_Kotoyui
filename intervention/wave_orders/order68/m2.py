"""#2979 M2（predict.md の条件）。python m2.py"""
import sys, json, time, hashlib
import numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave")
import kotoyui_symwave as S
H_ = "/mnt/project-files/kotoyui_results/order68/"
r3 = lambda x: round(float(x), 3); F = lambda x: np.fft.fft(x, norm="ortho"); Fi = lambda x: np.fft.ifft(x, norm="ortho"); ZERO = [0]
def P(k):
    f = F(k); a = np.abs(f); z = a == 0; ZERO[0] += int(z.sum()); return np.where(z, 1.0, f / np.where(z, 1.0, a))
BIND = {"mul": lambda k, v: k * v, "conv": lambda k, v: Fi(P(k) * F(v))}
UNB = {"mul": lambda r, k: r * np.conj(k), "conv": lambda r, k: Fi(np.conj(P(k)) * F(r))}
REC = {"add": lambda Y, T: Y + T, "phase": lambda Y, T: Y * np.exp(1j * np.imag(T * np.conj(Y)))}
READ = {"diff": lambda Y, H: Y - H, "tangent": lambda Y, H: 1j * H * np.imag(Y * np.conj(H))}
WAYS = {"W01": ("mul", "add", "diff"), "W09": ("mul", "phase", "diff"), "W19": ("conv", "add", "diff"), "W27": ("conv", "phase", "diff"), "W31": ("conv", "phase", "tangent")}
NS = (2, 8, 32, 128); SEEDS = range(20, 28); NM = ["名%d" % j for j in range(1, 129)]; TH = ["物%d" % j for j in range(1, 129)]; UN = ["記録していない名%d" % j for j in range(1, 17)]; UT = ["記録していない物%d" % j for j in range(1, 17)]
CAND = TH + UT + NM + UN
def run(D):
    agg = {}; sha_ok = True; tm = {w: 0.0 for w in WAYS}
    for seed in SEEDS:
        sy = {w: S.sym("%s#m種%d" % (w, seed), D).astype(np.complex128) for w in CAND + ["初めの波H"]}; H = sy["初めの波H"]; h0 = hashlib.sha256(H.tobytes()).hexdigest(); C = np.conj(np.stack([sy[w] for w in CAND]))
        for wn, (b, rec, rd) in WAYS.items():
            t0 = time.time(); Y = H.copy(); done = 0
            for N in NS:
                for j in range(done, N): Y = REC[rec](Y, BIND[b](sy[NM[j]], sy[TH[j]]))
                done = N; r = READ[rd](Y, H); a = agg.setdefault((wn, N), dict(ok=0, old_ok=0, new_ok=0, old_v=[], new_v=[], un_max=[], un_top=0, okpos=np.zeros(N)))
                for j in range(N):
                    sc = np.real(C @ UNB[b](r, sy[NM[j]])) / D; hit = int(np.argmax(sc) == j); a["ok"] += hit; a["okpos"][j] += hit
                    if j == 0: a["old_ok"] += hit; a["old_v"].append(sc[0])
                    if j == N - 1: a["new_ok"] += hit; a["new_v"].append(sc[N - 1])
                for u in UN:
                    sc = np.real(C @ UNB[b](r, sy[u])) / D; a["un_max"].append(sc[:N].max()); a["un_top"] += int(np.argmax(sc) < N)
            tm[wn] += time.time() - t0
        sha_ok &= (hashlib.sha256(H.tobytes()).hexdigest() == h0)
    out = {}
    for (wn, N), a in agg.items():
        pos = a["okpos"] / len(SEEDS); last = int(np.sum(np.cumprod((pos[::-1] >= 0.5))))
        out.setdefault(wn, {})["N=%d" % N] = dict(全部の組の正答="%d/%d" % (a["ok"], N * len(SEEDS)), 正答の割合=r3(a["ok"] / (N * len(SEEDS))), 一番古い組の正答="%d/8" % a["old_ok"], 一番古い組の得点=[r3(min(a["old_v"])), r3(np.mean(a["old_v"])), r3(max(a["old_v"]))], 一番新しい組の正答="%d/8" % a["new_ok"], 一番新しい組の得点=[r3(min(a["new_v"])), r3(np.mean(a["new_v"])), r3(max(a["new_v"]))],
                                                 新しい方から続けて半分以上の種で正答の組の数=last, 記録していない名から記録済みの物への最大=[r3(min(a["un_max"])), r3(np.mean(a["un_max"])), r3(max(a["un_max"]))], 記録していない名の首位が記録済みの物="%d/%d" % (a["un_top"], 16 * len(SEEDS)), 候補の中の記録済みの物の割合=r3(N / len(CAND)))
    return dict(成分=D, 初期波Hのsha256が前後で一致=bool(sha_ok), 処理の秒={k: r3(v) for k, v in tm.items()}, 保存量のバイト=dict(記憶の波=D * 16, 初期波=D * 16, 記号を全部持つとした時=len(CAND) * D * 16), 方式=out)
res = {"成分%d" % D: run(D) for D in (2048, 1024, 4096)}; res["零に成った成分の数"] = ZERO[0]
json.dump(res, open(H_ + "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for dn, r in res.items():
    if not isinstance(r, dict): print(dn, r); continue
    print("########", dn, r["初期波Hのsha256が前後で一致"], r["処理の秒"], r["保存量のバイト"])
    for wn, o in r["方式"].items():
        for k, v in o.items(): print(" ", wn, k, v["全部の組の正答"], "古", v["一番古い組の正答"], v["一番古い組の得点"][1], "新", v["一番新しい組の正答"], v["一番新しい組の得点"][1], "続", v["新しい方から続けて半分以上の種で正答の組の数"], "無", v["記録していない名から記録済みの物への最大"], v["記録していない名の首位が記録済みの物"])
