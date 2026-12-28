import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave"]
import kotoyui_symwave as S
D, NBMAX, SEEDS, NT, REP, UNS = 2048, 128, (56, 57), 16, 8, (0, 16)
def sym(n): return S.sym(n, D).astype(np.complex128)
def sc(x, cands): return np.real(np.conj(cands) @ x) / D
def top(s):
    m = s.max(); return int(np.argmax(s)) if (s == m).sum() == 1 else -1
OLD, NEW = NBMAX, NBMAX + 1
class Mem:
    def __init__(self, H, mode, cands): self.H = H; self.Y = H.copy(); self.mode = mode; self.cands = cands; self.log = []
    def read(self, k): return sc(np.conj(k) * (self.Y - self.H), self.cands)
    def write(self, k, v, exclude=None):
        if self.mode == "素": self.Y = self.Y + k * v; return None
        s = self.read(k).copy()
        if exclude is not None: s[exclude] = -np.inf
        j = int(np.argmax(s)); self.Y = self.Y + k * (v - s[j] * self.cands[j]); return j, float(s[j])
    def size(self): return float(np.sum(np.abs(self.Y - self.H) ** 2) / D)
rows = []
for sd in SEEDS:
    tg = "種%d" % sd
    nm = [sym("名%d#%s" % (j, tg)) for j in range(NBMAX)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NBMAX)]
    un = [sym("外名%d#%s" % (j, tg)) for j in range(16)]; ut = [sym("外物%d#%s" % (j, tg)) for j in range(16)]
    for q in range(NT):
        k = sym("対象名%d#%s" % (q, tg)); old = sym("旧%d#%s" % (q, tg)); new = sym("新%d#%s" % (q, tg))
        cands = np.stack(th + [old, new] + ut); H = sym("初期足#%s#%d" % (tg, q))
        for NB in (32, 128):
            for mode, excl in (("素", False), ("ウ", False), ("ウ", True)):
                m = Mem(H, mode, cands); first = []
                for j in range(NB):
                    r = m.write(nm[j], th[j])
                    if r: first.append((r[0] == j, abs(r[1])))
                bg0 = sum(top(m.read(nm[j])) == j for j in range(NB)); z0 = m.size()
                r1 = m.write(k, old); taught1 = float(m.read(k)[OLD])
                for _ in range(REP - 1): m.write(k, old)
                s = m.read(k); pre_top = top(s); pre_old = float(s[OLD]); others = np.delete(s, [OLD]); pre_noise = float(others.max())
                r = m.write(k, new, exclude=OLD if excl else None)
                sub = None if r is None else ("旧" if r[0] == OLD else "新" if r[0] == NEW else "その他")
                done = 0
                for u in UNS:
                    while done < u: m.write(un[done], ut[done]); done += 1
                    s = m.read(k); t = top(s)
                    rows.append(dict(種=sd, 対象=q, 背景=NB, 式=mode, 旧を除く=excl, 外=u, 直前に旧が首位=pre_top == OLD, 直前の旧=pre_old, 直前の旧以外の最大=pre_noise, 引いた物=sub, 引いた得点=None if r is None else r[1],
                                     新=float(s[NEW]), 旧=float(s[OLD]), 首位="新" if t == NEW else "旧" if t == OLD else "同点" if t < 0 else "その他",
                                     背景の正答_教える前=bg0, 背景の正答_今=sum(top(m.read(nm[j])) == j for j in range(NB)), 大きさ_背景=z0, 大きさ_今=m.size(),
                                     初回に引いた得点の平均=float(np.mean([a for _, a in first])) if first else None, 初回に引いた得点の最大=float(max(a for _, a in first)) if first else None,
                                     初回に自分の物を引いた数=sum(1 for ok, _ in first if ok) if first else None, 対象の初回に引いた得点=None if r1 is None else abs(r1[1]), 対象の1回目の後の得点=taught1))
A = lambda v: round(float(np.mean(v)), 3)
summ = {}
for NB in (32, 128):
    for mode, excl in (("素", False), ("ウ", False), ("ウ", True)):
        for u in UNS:
            rr = [r for r in rows if r["背景"] == NB and r["式"] == mode and r["旧を除く"] == excl and r["外"] == u]
            e = dict(分母=len(rr), 直前に旧が首位=sum(r["直前に旧が首位"] for r in rr), 直前の旧=A([r["直前の旧"] for r in rr]), 直前の旧以外の最大=A([r["直前の旧以外の最大"] for r in rr]),
                     引いた物={x: sum(1 for r in rr if r["引いた物"] == x) for x in ("旧", "新", "その他")}, 引いた得点=None if mode == "素" else A([r["引いた得点"] for r in rr]),
                     首位={x: sum(1 for r in rr if r["首位"] == x) for x in ("新", "旧", "その他", "同点")}, 新=A([r["新"] for r in rr]), 旧=A([r["旧"] for r in rr]),
                     背景の正答_教える前="%d/%d" % (sum(r["背景の正答_教える前"] for r in rr), NB * len(rr)), 背景の正答_今="%d/%d" % (sum(r["背景の正答_今"] for r in rr), NB * len(rr)),
                     大きさ_背景=A([r["大きさ_背景"] for r in rr]), 大きさ_今=A([r["大きさ_今"] for r in rr]),
                     初回に引いた得点の平均=None if mode == "素" else A([r["初回に引いた得点の平均"] for r in rr]), 初回に引いた得点の最大=None if mode == "素" else round(max(r["初回に引いた得点の最大"] for r in rr), 3),
                     対象の初回に引いた得点=None if mode == "素" else A([r["対象の初回に引いた得点"] for r in rr]), 対象の1回目の後の得点=A([r["対象の1回目の後の得点"] for r in rr]))
            name = "背景%d %s%s 外%d" % (NB, mode, "・旧を除く" if excl else "", u); summ[name] = e; print(name, json.dumps(e, ensure_ascii=False))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 対象=NT, 反復=REP, 外=list(UNS), 候補=146), まとめ=summ, 行=rows), open("/mnt/project-files/kotoyui_results/order81/result.json", "w"), ensure_ascii=False, indent=1)
