import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory"]
import kotoyui_symwave as S, kotoyui_wavememory as W
D, NB, SEEDS, NT, REP, UNS = 2048, 32, (60, 61), 16, 8, (0, 4, 16)
def sym(n): return S.sym(n, D).astype(np.complex128)
def sc(x, cands): return np.real(np.conj(cands) @ x) / D
def top(s):
    m = s.max(); return int(np.argmax(s)) if (s == m).sum() == 1 else -1
OLD, NEW = NB, NB + 1
def lab(t): return "新" if t == NEW else "旧" if t == OLD else "同点" if t < 0 else "その他"
class Long:
    def __init__(self, H, cands): self.H = H; self.Y = H.copy(); self.cands = cands
    def read(self, k): return sc(np.conj(k) * (self.Y - self.H), self.cands)
    def write_u(self, k, v, w=1.0):
        s = self.read(k); j = int(np.argmax(s)); self.Y = self.Y + w * k * (v - s[j] * self.cands[j])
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
                ss = sc(W.UNBIND["conv"](W.READ["diff"](Sm.Y[0], Sm.H[0]), k), cands)
                o = np.argsort(ss)[::-1]; a, b = max(float(ss[o[0]]), 0.0), max(float(ss[o[1]]), 0.0); w = (a - b) / (a + b) if a + b > 0 else 0.0; j = int(o[0])
                for mode, ww, times in (("無条件", 1.0, 1), ("重み", w, 1)) + ((("無条件8回", 1.0, 8), ("重み8回", w, 8)) if not has_new else ()):
                    Lc = L.copy()
                    for _ in range(times): Lc.write_u(k, cands[j], ww)
                    s = Lc.read(k); now = [top(Lc.read(nm[i])) == i for i in range(NB)]
                    rows.append(dict(種=sd, 対象=q, 短期に新=has_new, 外=u, 転送=mode, 重み=w, a=a, b=b, 短期の首位=lab(top(ss)), 長期の首位=lab(top(s)), 長期の新=float(s[NEW]), 長期の旧=float(s[OLD]),
                                     長期の渡した物=float(s[j]), 背景の元の正解=sum(bok), 喪失=sum(1 for i in range(NB) if bok[i] and not now[i])))
A = lambda v: round(float(np.mean(v)), 3)
summ = {}
for has_new in (True, False):
    for u in UNS:
        for mode in ("無条件", "重み", "無条件8回", "重み8回"):
            rr = [r for r in rows if r["短期に新"] == has_new and r["外"] == u and r["転送"] == mode]
            if not rr: continue
            ws = sorted(r["重み"] for r in rr)
            e = dict(分母=len(rr), 重み=dict(最小=round(ws[0], 3), 中央値=round(float(np.median(ws)), 3), 最大=round(ws[-1], 3)), 短期の首位={x: sum(1 for r in rr if r["短期の首位"] == x) for x in ("新", "旧", "その他")},
                     長期の首位={x: sum(1 for r in rr if r["長期の首位"] == x) for x in ("新", "旧", "その他", "同点")}, 長期の新=A([r["長期の新"] for r in rr]), 長期の旧=A([r["長期の旧"] for r in rr]), 長期の旧の最小=round(min(r["長期の旧"] for r in rr), 3),
                     長期の渡した物=A([r["長期の渡した物"] for r in rr]), 喪失="%d/%d" % (sum(r["喪失"] for r in rr), sum(r["背景の元の正解"] for r in rr)))
            name = "%s 外%d %s" % ("新あり" if has_new else "新なし", u, mode); summ[name] = e
            print(name, "| 重み", e["重み"], "| 長期", e["長期の首位"], "新%.2f 旧%.2f(最小%.2f) 渡%.2f" % (e["長期の新"], e["長期の旧"], e["長期の旧の最小"], e["長期の渡した物"]), "| 喪失", e["喪失"])
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 反復=REP, 外=list(UNS), 候補=50, 重み="(a-b)/(a+b)。a、b は短期の上位 2 つの得点の正の部分"), まとめ=summ, 行=rows), open("/mnt/project-files/kotoyui_results/order83/result.json", "w"), ensure_ascii=False, indent=1)
