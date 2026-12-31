# order119（#3701、predict.md の条件）。python pairkeep.py
import sys, json, itertools, numpy as np
sys.path.insert(0, "/mnt/project-files/kotoyui_parts_lib/symwave")
import kotoyui_symwave as S
D, NS, SEEDS, EPS = 2048, 16, (102, 103), 1e-9
_c = {}
def sym(n):
    if n not in _c: _c[n] = S.sym(n, D).astype(np.complex128)
    return _c[n]
def cos(a, b): return float(np.real(np.vdot(a, b)) / (np.linalg.norm(a) * np.linalg.norm(b)))
def prod(names):
    out = np.ones(D, np.complex128)
    for n in names: out = out * sym(n)
    return out
def terms(method, sents, attrs):
    if method == "1重ね": return [(w,) for s in sents for w in s]
    if method == "2文内の掛け": return [p for s in sents for p in itertools.combinations(s, 2)]
    if method == "3区切りなしの掛け": return list(itertools.combinations([w for s in sents for w in s], 2))
    if method == "4役割つき": return [(s[0], at, s[1]) for s, at in zip(sents, attrs)]
def memory(ts, canonical=True):
    ts = [tuple(sorted(t)) for t in ts]
    if canonical: ts = sorted(ts)
    M = np.zeros(D, np.complex128)
    for t in ts: M = M + prod(t)
    return M
METHODS = ("1重ね", "2文内の掛け", "3区切りなしの掛け", "4役割つき")
rows, waves, aux = [], [], []
for sd in SEEDS:
    for i in range(NS):
        tag = "#場%d#種%d" % (i, sd)
        a, b, x, y, v, P, Q, z = ("%s%s" % (r, tag) for r in ("対象a", "対象b", "値x", "値y", "共通v", "属性P", "属性Q", "別z"))
        cands = [x] + ["候補c%d%s" % (k, tag) for k in range(1, 8)]
        attrs = (P, Q)
        TYPES = {"在り": (((a, x, v), (b, y, v)), a), "入れ替え": (((b, x, v), (a, y, v)), a), "無し": (((a, x, v), (b, y, v)), b), "値なし": (((a, z, v), (b, y, v)), a)}
        for m in METHODS:
            Ms = {}
            for ty, (sents, T) in TYPES.items():
                ts = terms(m, sents, attrs); M = memory(ts); Ms[ty] = M
                waves.append(dict(種=sd, 場面=i, 方式=m, 型=ty, 文の順に足した波との差の最大=float(np.abs(M - memory(ts, False)).max()), 波の大きさの二乗割る成分=float(np.vdot(M, M).real / D)))
                reads = {"主": M * np.conj(prod((T, P)) if m == "4役割つき" else sym(T))}
                if m == "1重ね": reads["素"] = M
                for rn, r in reads.items():
                    sc = np.array([cos(sym(c), r) for c in cands]); oth = float(sc[1:].max()); xs = float(sc[0])
                    rows.append(dict(種=sd, 場面=i, 方式=m + ("（素の読み）" if rn == "素" else ""), 型=ty, x=xs, ほかの最大=oth, xひくほかの最大=xs - oth,
                                     順位=int(1 + (sc[1:] > xs + EPS).sum()), 単独の首位=bool(xs > oth + EPS), 同点=bool(abs(xs - oth) <= EPS), 有限=bool(np.isfinite(sc).all())))
            waves.append(dict(種=sd, 場面=i, 方式=m, 型="在りと入れ替えの波の差の最大", 値=float(np.abs(Ms["在り"] - Ms["入れ替え"]).max())))
            if m == "2文内の掛け":
                r = Ms["在り"] * np.conj(sym(v)); aux.append(dict(種=sd, 場面=i, **{k: cos(sym(n), r) for k, n in (("a", a), ("b", b), ("x", x), ("y", y))}))
json.dump(dict(条件=dict(D=D, 種=list(SEEDS), 場面=NS, 型="complex128", 同等の幅=EPS), 行=rows, 波=waves, 補助_方式2を共通の語で解く=aux), open("result.json", "w"), ensure_ascii=False)
L = []; P_ = L.append
st = lambda v: "%.3f(%.3f〜%.3f)" % (float(np.mean(v)), min(v), max(v))
ms = METHODS[:1] + ("1重ね（素の読み）",) + METHODS[1:]
get = lambda m, ty, k, sd=None: [r[k] for r in rows if r["方式"] == m and r["型"] == ty and (sd is None or r["種"] == sd)]
P_("order119 条件: 成分 %d、種 %s、各 %d 場面、complex128。全部の値が有限: %s" % (D, SEEDS, NS, all(r["有限"] for r in rows)))
P_("\n[x の cos 平均(最小〜最大)。32 場面]")
for m in ms: P_("%s | " % m + " | ".join("%s %s" % (ty, st(get(m, ty, "x"))) for ty in ("在り", "入れ替え", "無し", "値なし")))
P_("\n[ほかの 7 候補の最大 平均(最小〜最大)]")
for m in ms: P_("%s | " % m + " | ".join("%s %s" % (ty, st(get(m, ty, "ほかの最大"))) for ty in ("在り", "入れ替え", "無し", "値なし")))
P_("\n[x が単独の首位の数 / 32。同点の数]")
for m in ms: P_("%s | " % m + " | ".join("%s %d（同点 %d）" % (ty, sum(get(m, ty, "単独の首位")), sum(get(m, ty, "同点"))) for ty in ("在り", "入れ替え", "無し", "値なし")))
P_("\n[x の順位の分布（1 位〜8 位の数）]")
for m in ms: P_("%s | " % m + " | ".join("%s %s" % (ty, [get(m, ty, "順位").count(k) for k in range(1, 9)]) for ty in ("在り", "入れ替え", "無し", "値なし")))
for other in ("入れ替え", "無し"):
    P_("\n[第一の判定: x の cos が 在り ＞ %s の場面の数（差 = 在り − %s）]" % (other, other) if other == "入れ替え" else "\n[別の記録: 在り ＞ %s の場面の数（差 = 在り − %s）]" % (other, other))
    for m in ms:
        parts = []
        for sd in SEEDS + (None,):
            d = np.array(get(m, "在り", "x", sd)) - np.array(get(m, other, "x", sd))
            parts.append("%s: 大 %d、同等 %d、小 %d、差 %s" % ("種%d" % sd if sd else "計", int((d > EPS).sum()), int((np.abs(d) <= EPS).sum()), int((d < -EPS).sum()), st(d)))
        P_("%s | " % m + " | ".join(parts))
P_("\n[波の差]")
for m in METHODS:
    P_("%s | 在り と 入れ替え の波の差の最大: %s | 文の順に足した波との差の最大: %.3g | 波の大きさの二乗 ÷ 成分（在り）: %s" % (m, st([w["値"] for w in waves if w["方式"] == m and w["型"] == "在りと入れ替えの波の差の最大"]),
       max(w["文の順に足した波との差の最大"] for w in waves if w["方式"] == m and "値" not in w), st([w["波の大きさの二乗割る成分"] for w in waves if w["方式"] == m and w["型"] == "在り"])))
P_("\n[補助: 方式 2 の 在り の記憶を共通の語 v で解いた cos]")
P_(" | ".join("%s %s" % (k, st([r[k] for r in aux])) for k in "abxy"))
open("summary.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
