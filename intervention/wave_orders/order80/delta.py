import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave"]
import kotoyui_symwave as S
D, NB, SEEDS, NT, REPS, UNS = 2048, 32, (54, 55), 16, (1, 2, 4, 8), (0, 4, 8, 16)
def sym(n): return S.sym(n, D).astype(np.complex128)
def sc(x, cands): return np.real(np.conj(cands) @ x) / D
def top(s):
    m = s.max(); return int(np.argmax(s)) if (s == m).sum() == 1 else -1
class Mem:
    def __init__(self, H, mode, cands): self.H = H; self.Y = H.copy(); self.mode = mode; self.cands = cands
    def rvec(self, k): return np.conj(k) * (self.Y - self.H)
    def read(self, k): return sc(self.rvec(k), self.cands)
    def write(self, k, v):
        if self.mode == "素": self.Y = self.Y + k * v
        elif self.mode == "ア": self.Y = self.Y + k * (v - self.rvec(k))
        elif self.mode == "イ": s = float(sc(self.rvec(k), v[None, :])[0]); self.Y = self.Y + (1 - s) * k * v
        elif self.mode == "ウ":
            s = self.read(k); j = int(np.argmax(s)); self.Y = self.Y + k * (v - s[j] * self.cands[j])
    def size(self): return float(np.sum(np.abs(self.Y - self.H) ** 2) / D)
MODES = ("素", "イ", "ウ")
rows, rowsA = [], []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
    un = [sym("外名%d#%s" % (j, tg)) for j in range(16)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); old = sym("旧%d#%s" % (q, tg)); new = sym("新%d#%s" % (q, tg))
        cands = np.stack(th + [old, new] + ut); OLD, NEW = NB, NB + 1; H = sym("初期足#%s#%d" % (tg, q))
        def fresh(mode, bgmode=None):
            m = Mem(H, bgmode or mode, cands)
            for j in range(NB): m.write(nm[j], th[j])
            m.mode = mode; return m
        def bg_ok(m): return [top(m.read(nm[j])) == j for j in range(NB)]
        # ア: 背景は普通に書き、1 件の更新の前後だけを見る
        m = fresh("ア", "素"); b0 = sum(bg_ok(m)); z0 = m.size(); m.write(k, old); b1 = sum(bg_ok(m)); z1 = m.size(); s = m.read(k)
        dev = float(np.max(np.abs(m.Y - (H + k * old))))
        rowsA.append(dict(種=sd, 対象=q, 背景の正解_前=b0, 背景の正解_後=b1, 大きさ_前=z0, 大きさ_後=z1, 教えた物の得点=float(s[OLD]), H足す1組との差の最大=dev))
        for mode in MODES:
            base = fresh(mode); bok = bg_ok(base); z_bg = base.size()
            for n in REPS:
                for corr in (True, False):
                    m = fresh(mode)
                    for _ in range(n): m.write(k, old)
                    s_before = m.read(k)
                    if corr: m.write(k, new)
                    done = 0
                    for u in UNS:
                        while done < u: m.write(un[done], ut[done]); done += 1
                        s = m.read(k); t = top(s); now = bg_ok(m)
                        rows.append(dict(種=sd, 対象=q, 式=mode, 反復=n, 訂正=corr, 外=u, 新=float(s[NEW]), 旧=float(s[OLD]), 反復の後の旧=float(s_before[OLD]),
                                         首位="新" if t == NEW else "旧" if t == OLD else "同点" if t < 0 else "その他", 背景の元の正解=sum(bok), 喪失=sum(1 for j in range(NB) if bok[j] and not now[j]), 大きさ=m.size(), 背景だけの大きさ=z_bg))
A = lambda v: round(float(np.mean(v)), 3)
summ = {"ア": dict(件=len(rowsA), 背景の正解_前=sum(r["背景の正解_前"] for r in rowsA), 背景の正解_後=sum(r["背景の正解_後"] for r in rowsA), 大きさ_前=A([r["大きさ_前"] for r in rowsA]), 大きさ_後=A([r["大きさ_後"] for r in rowsA]),
                    教えた物の得点=A([r["教えた物の得点"] for r in rowsA]), H足す1組との差の最大=max(r["H足す1組との差の最大"] for r in rowsA))}
print("ア", json.dumps(summ["ア"], ensure_ascii=False))
for mode in MODES:
    for corr in (True, False):
        print(mode, "訂正あり" if corr else "訂正なし")
        for n in REPS:
            line = []
            for u in UNS:
                rr = [r for r in rows if r["式"] == mode and r["反復"] == n and r["訂正"] == corr and r["外"] == u]
                c = {x: sum(1 for r in rr if r["首位"] == x) for x in ("新", "旧", "その他", "同点")}
                e = dict(首位=c, 分母=len(rr), 新=A([r["新"] for r in rr]), 旧=A([r["旧"] for r in rr]), 旧の最小=round(min(r["旧"] for r in rr), 3), 旧の最大=round(max(r["旧"] for r in rr), 3), 反復の後の旧=A([r["反復の後の旧"] for r in rr]),
                         喪失=sum(r["喪失"] for r in rr), 背景の元の正解=sum(r["背景の元の正解"] for r in rr), 大きさ=A([r["大きさ"] for r in rr]), 背景だけの大きさ=A([r["背景だけの大きさ"] for r in rr]))
                summ["%s %s 反復%d 外%d" % (mode, "訂正あり" if corr else "訂正なし", n, u)] = e
                line.append("外%d 新%d 旧%d 他%d (%.2f/%.2f) 喪失%d/%d 大%.1f" % (u, c["新"], c["旧"], c["その他"] + c["同点"], e["新"], e["旧"], e["喪失"], e["背景の元の正解"], e["大きさ"]))
            print("  反復%d [反復後の旧 %.2f]:" % (n, e["反復の後の旧"]), " | ".join(line))
json.dump(dict(条件=dict(D=D, 背景=NB, 種=list(SEEDS), 対象=NT, 反復=list(REPS), 外=list(UNS), 候補=50), まとめ=summ, ア=rowsA, 行=rows), open("/mnt/project-files/kotoyui_results/order80/result.json", "w"), ensure_ascii=False, indent=1)
