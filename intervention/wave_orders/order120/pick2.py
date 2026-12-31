# order120（#3705、predict.md の条件）。python pick2.py
import sys, json, itertools, numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave")
import kotoyui_symwave as S
D, NS, SEEDS, EPS = 2048, 16, (104, 105), 1e-9
_c = {}
def sym(n):
    if n not in _c: _c[n] = S.sym(n, D).astype(np.complex128)
    return _c[n]
def cos(a, b): return float(np.real(np.vdot(a, b)) / (np.linalg.norm(a) * np.linalg.norm(b)))
def prod(names):
    out = np.ones(D, np.complex128)
    for n in names: out = out * sym(n)
    return out
def terms(method, sents):
    if method == "2文内の掛け": return [p for s in sents for p in itertools.combinations(s, 2)]
    if method == "3区切りなしの掛け": return list(itertools.combinations([w for s in sents for w in s], 2))
def memory(ts, canonical=True):
    ts = [tuple(sorted(t)) for t in ts]
    if canonical: ts = sorted(ts)
    M = np.zeros(D, np.complex128)
    for t in ts: M = M + prod(t)
    return M
METHODS = ("2文内の掛け", "3区切りなしの掛け")
rows, sets, waves = [], [], []
for sd in SEEDS:
    for i in range(NS):
        tag = "#組%d#種%d" % (i, sd)
        a, b, x, y, v = ("%s%s" % (r, tag) for r in ("対象a", "対象b", "値x", "値y", "共通v"))
        cands = [x, y] + ["候補c%d%s" % (k, tag) for k in range(1, 7)]; lab = ["x", "y"] + ["c%d" % k for k in range(1, 7)]
        ARR = {"配置1": (((a, x, v), (b, y, v)), {"a": "x", "b": "y"}), "配置2": (((b, x, v), (a, y, v)), {"a": "y", "b": "x"})}
        for m in METHODS:
            Ms, ok = {}, []
            for an, (sents, right) in ARR.items():
                ts = terms(m, sents); M = memory(ts); Ms[an] = M
                waves.append(dict(種=sd, 組=i, 方式=m, 配置=an, 文の順を逆にした記憶との差の最大=float(np.abs(M - memory(terms(m, sents[::-1]))).max()),
                                  文の順のまま足した波との差の最大=float(np.abs(M - memory(ts, False)).max()), 文の順を逆にしてそのまま足した波との差の最大=float(np.abs(M - memory(terms(m, sents[::-1]), False)).max())))
                for tn, T in (("a", a), ("b", b)):
                    r = M * np.conj(sym(T)); sc = np.array([cos(sym(c), r) for c in cands])
                    ri = lab.index(right[tn]); oi = 1 - ri; rest = np.delete(sc, ri)
                    top = float(sc.max()); tops = [lab[k] for k in range(8) if abs(sc[k] - top) <= EPS]
                    sole = bool(sc[ri] > rest.max() + EPS); fin = bool(np.isfinite(sc).all())
                    kind = "正しい値" if sole else ("同点" if len(tops) > 1 else ("相手の値" if tops[0] == lab[oi] else "出て来ない候補"))
                    rows.append(dict(種=sd, 組=i, 方式=m, 配置=an, T=tn, 正しい値=right[tn], 得点=dict(zip(lab, map(float, sc))), 正しい値の得点=float(sc[ri]), 相手の値の得点=float(sc[oi]),
                                     出て来ない候補の最大=float(sc[2:].max()), 正ひく相手=float(sc[ri] - sc[oi]), 首位=tops, 首位の内訳=kind, 単独の首位で正しい=sole and fin, 有限=fin))
                    ok.append(sole and fin)
            sets.append(dict(種=sd, 組=i, 方式=m, 正しい数=int(sum(ok)), 四通り全部=bool(all(ok)), 二配置の波の差の最大=float(np.abs(Ms["配置1"] - Ms["配置2"]).max())))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 組=NS, 型="complex128", 同点の幅=EPS), 行=rows, 組ごと=sets, 波=waves), open("result.json", "w"), ensure_ascii=False)
L = []; P_ = L.append
st = lambda v: "%.3f(%.3f〜%.3f)" % (float(np.mean(v)), min(v), max(v))
P_("order120 条件: 成分 %d、種 %s、各 %d 組、complex128。全部の値が有限: %s。行 %d" % (D, SEEDS, NS, all(r["有限"] for r in rows), len(rows)))
for m in METHODS:
    R = [r for r in rows if r["方式"] == m]; G = [g for g in sets if g["方式"] == m]
    P_("\n[%s]" % m)
    P_("第一の判定: 4 通り全部で正しい値が単独の首位の組: " + "、".join("種%d %d/16" % (sd, sum(g["四通り全部"] for g in G if g["種"] == sd)) for sd in SEEDS) + "、計 %d/32" % sum(g["四通り全部"] for g in G))
    P_("組ごとの正しい数（0〜4 の組の数）: %s" % [sum(1 for g in G if g["正しい数"] == k) for k in range(5)])
    P_("4 通りごとの、正しい値が単独の首位の数 / 32: " + "、".join("%s T=%s %d" % (an, tn, sum(r["単独の首位で正しい"] for r in R if r["配置"] == an and r["T"] == tn)) for an in ("配置1", "配置2") for tn in "ab"))
    P_("首位の内訳（128 通り）: " + "、".join("%s %d" % (k, sum(1 for r in R if r["首位の内訳"] == k)) for k in ("正しい値", "相手の値", "出て来ない候補", "同点")))
    P_("正しい値の得点 %s | 相手の値の得点 %s | 出て来ない候補の最大 %s" % (st([r["正しい値の得点"] for r in R]), st([r["相手の値の得点"] for r in R]), st([r["出て来ない候補の最大"] for r in R])))
    for sd in SEEDS: P_("正しい値 − 相手の値 種%d: %s" % (sd, st([r["正ひく相手"] for r in R if r["種"] == sd])))
    d1 = np.array([r["正ひく相手"] for r in R if r["配置"] == "配置1"]); d2 = np.array([r["正ひく相手"] for r in R if r["配置"] == "配置2"])
    P_("正しい値 − 相手の値 計: %s、大きさ %s | 配置 1 と配置 2 の差の和の大きさの最大（符号だけ逆なら 0）: %.3g" % (st(np.r_[d1, d2]), st(np.abs(np.r_[d1, d2])), float(np.abs(d1 + d2).max())))
    P_("2 配置の波の差の最大: %s" % st([g["二配置の波の差の最大"] for g in G]))
    W = [w for w in waves if w["方式"] == m]
    P_("文の順を逆にした記憶との差の最大: %.3g | 文の順のまま足した波との差の最大: %.3g | 文の順を逆にしてそのまま足した波との差の最大: %.3g" % (max(w["文の順を逆にした記憶との差の最大"] for w in W), max(w["文の順のまま足した波との差の最大"] for w in W), max(w["文の順を逆にしてそのまま足した波との差の最大"] for w in W)))
open("summary.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
