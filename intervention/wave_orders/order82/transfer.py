import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory"]
import kotoyui_symwave as S, kotoyui_wavememory as W
D, NB, SEEDS, NT, REP, UNS = 2048, 32, (58, 59), 16, 8, (0, 4, 16)
def sym(n): return S.sym(n, D).astype(np.complex128)
def sc(x, cands): return np.real(np.conj(cands) @ x) / D
def top(s):
    m = s.max(); return int(np.argmax(s)) if (s == m).sum() == 1 else -1
OLD, NEW = NB, NB + 1
def lab(t): return "新" if t == NEW else "旧" if t == OLD else "同点" if t < 0 else "その他"
class Long:
    def __init__(self, H, cands): self.H = H; self.Y = H.copy(); self.cands = cands
    def read(self, k): return sc(np.conj(k) * (self.Y - self.H), self.cands)
    def write_u(self, k, v):
        s = self.read(k); j = int(np.argmax(s)); self.Y = self.Y + k * (v - s[j] * self.cands[j]); return j, float(s[j])
    def copy(self): c = Long(self.H, self.cands); c.Y = self.Y.copy(); return c
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
    un = [sym("外名%d#%s" % (j, tg)) for j in range(16)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); old = sym("旧%d#%s" % (q, tg)); new = sym("新%d#%s" % (q, tg))
        cands = np.stack(th + [old, new] + ut)
        L = Long(sym("初期足#%s#%d" % (tg, q)), cands)
        for j in range(NB): L.write_u(nm[j], th[j])
        for _ in range(REP): L.write_u(k, old)
        bok = [top(L.read(nm[j])) == j for j in range(NB)]
        for has_new in (True, False):
            Sm = W.Memory("W27", [sym("初期位#%s#%d" % (tg, q))])
            for j in range(NB): Sm.write(nm[j], th[j])
            if has_new: Sm.write(k, new)
            done = 0
            for u in UNS:
                while done < u: Sm.write(un[done], ut[done]); done += 1
                rvec = W.UNBIND["conv"](W.READ["diff"](Sm.Y[0], Sm.H[0]), k); ss = sc(rvec, cands); st = top(ss)
                for mode in ("①なし", "②波をそのまま", "③首位をウで"):
                    Lc = L.copy(); sub = None
                    if mode == "②波をそのまま": Lc.Y = Lc.Y + k * rvec
                    elif mode == "③首位をウで":
                        j = int(np.argmax(ss)); r = Lc.write_u(k, cands[j]); sub = lab(r[0])
                    s = Lc.read(k); now = [top(Lc.read(nm[j])) == j for j in range(NB)]
                    rows.append(dict(種=sd, 対象=q, 短期に新=has_new, 外=u, 転送=mode, 短期の首位=lab(st), 短期の新=float(ss[NEW]), 短期の旧=float(ss[OLD]), 短期の首位の得点=float(ss.max()),
                                     長期の首位=lab(top(s)), 長期の新=float(s[NEW]), 長期の旧=float(s[OLD]), 長期の首位の得点=float(s.max()), 引いた物=sub, 背景の元の正解=sum(bok), 喪失=sum(1 for j in range(NB) if bok[j] and not now[j]),
                                     足した波の大きさ=float(np.sum(np.abs(rvec) ** 2) / D) if mode == "②波をそのまま" else None))
A = lambda v: round(float(np.mean(v)), 3)
summ = {}
for has_new in (True, False):
    for u in UNS:
        for mode in ("①なし", "②波をそのまま", "③首位をウで"):
            rr = [r for r in rows if r["短期に新"] == has_new and r["外"] == u and r["転送"] == mode]
            cnt = lambda key: {x: sum(1 for r in rr if r[key] == x) for x in ("新", "旧", "その他", "同点")}
            e = dict(分母=len(rr), 短期の首位=cnt("短期の首位"), 短期の新=A([r["短期の新"] for r in rr]), 短期の首位の得点=A([r["短期の首位の得点"] for r in rr]), 長期の首位=cnt("長期の首位"), 長期の新=A([r["長期の新"] for r in rr]), 長期の旧=A([r["長期の旧"] for r in rr]),
                     長期の首位の得点=A([r["長期の首位の得点"] for r in rr]), 喪失="%d/%d" % (sum(r["喪失"] for r in rr), sum(r["背景の元の正解"] for r in rr)),
                     足した波の大きさ=A([r["足した波の大きさ"] for r in rr]) if mode == "②波をそのまま" else None, 引いた物={x: sum(1 for r in rr if r["引いた物"] == x) for x in ("旧", "新", "その他")} if mode == "③首位をウで" else None)
            name = "%s 外%d %s" % ("新あり" if has_new else "新なし", u, mode); summ[name] = e
            print(name, "| 短期", e["短期の首位"], e["短期の新"], e["短期の首位の得点"], "| 長期", e["長期の首位"], "新%.2f 旧%.2f 首位%.2f" % (e["長期の新"], e["長期の旧"], e["長期の首位の得点"]), "| 喪失", e["喪失"], "| 波", e["足した波の大きさ"], "| 引", e["引いた物"])
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 反復=REP, 外=list(UNS), 候補=50), まとめ=summ, 行=rows), open("/mnt/project-files/kotoyui_results/order82/result.json", "w"), ensure_ascii=False, indent=1)
