import sys, json, numpy as np
sys.path[:0] = ["/mnt/project-files/kotoyui_parts_lib/symwave", "/mnt/project-files/kotoyui_parts_lib/_candidate_wavememory"]
import kotoyui_symwave as S, kotoyui_wavememory as W
D, NB, SEEDS, QUADS = 2048, 32, (46, 47), 8
def sym(n): return S.sym(n, D).astype(np.complex128)
def top_ok(sc, j):
    m = sc.max(); return bool(sc[j] == m and (sc == m).sum() == 1)
CONDS = {"追加なし": [], "甲支持乙反証": [("甲", "支"), ("乙", "反")], "乙支持甲反証": [("乙", "支"), ("甲", "反")], "丙支持丁反証": [("丙", "支"), ("丁", "反")],
         "相反": [("甲", "支"), ("乙", "反"), ("乙", "支"), ("甲", "反")]}
out = {"条件": dict(D=D, 背景=NB, 種=list(SEEDS), 四人組=QUADS, 方式="W01"), "枠": {}}
for frame, prior in (("背景に支持あり", True), ("背景に支持なし", False)):
    rows = []
    for sd in SEEDS:
        for q in range(QUADS):
            tg = "種%d組%d" % (sd, q)
            nm = [sym("名%d#%s" % (j, tg)) for j in range(NB)]; th = [sym("物%d#%s" % (j, tg)) for j in range(NB)]
            sp = {p: sym("話者%s#%s" % (p, tg)) for p in "甲乙丙丁"}; ev = {"支": sym("支持#" + tg), "反": sym("反証#" + tg)}
            cands = np.stack(th + [ev["支"], ev["反"]]); SUP, CON = NB, NB + 1
            for order in ("甲乙", "乙甲"):
                def build(extra):
                    m = W.Memory("W01", [sym("初期#" + tg)])
                    for j in range(NB): m.write(nm[j], th[j])
                    if prior:
                        for p in order + "丙丁": m.write(sp[p], ev["支"])
                    for p, e in extra: m.write(sp[p], ev[e])
                    return m
                base = build([]); bok = [top_ok(base.read(nm[j], cands), j) for j in range(NB)]
                r = dict(種=sd, 組=q, 順=order)
                for cond, ex in CONDS.items():
                    m = build(ex); d = {}
                    for p in "甲乙丙丁":
                        sc = m.read(sp[p], cands); d[p + "支"] = float(sc[SUP]); d[p + "反"] = float(sc[CON])
                    d["正味の差"] = (d["甲支"] - d["甲反"]) - (d["乙支"] - d["乙反"])
                    d["喪失"] = sum(1 for j in range(NB) if bok[j] and not top_ok(m.read(nm[j], cands), j))
                    r[cond] = d
                rows.append(r)
    A = lambda f: float(np.mean([f(r) for r in rows])); summ = {}
    for cond in CONDS:
        v = [r[cond]["正味の差"] for r in rows]
        summ[cond] = dict(正味の差=dict(平均=round(float(np.mean(v)), 4), 最小=round(min(v), 4), 最大=round(max(v), 4)),
                          得点の平均={k: round(A(lambda r: r[cond][k]), 4) for k in ("甲支", "甲反", "乙支", "乙反", "丙支", "丙反", "丁支", "丁反")}, 喪失=sum(r[cond]["喪失"] for r in rows))
    summ["逆転"] = "%d/%d" % (sum(1 for r in rows if r["甲支持乙反証"]["正味の差"] > 0 and r["乙支持甲反証"]["正味の差"] < 0), len(rows))
    for c in ("丙支持丁反証", "相反"):
        v = [abs(r[c]["正味の差"] - r["追加なし"]["正味の差"]) for r in rows]; summ[c + "での正味の差の変化の絶対値"] = dict(平均=round(float(np.mean(v)), 4), 最大=round(max(v), 4))
    # 追加なし（未確認）と相反の読み分け: 甲と乙それぞれ（分母 64）
    def rng(c, k): v = [r[c][p + k] for r in rows for p in "甲乙"]; return dict(最小=round(min(v), 4), 最大=round(max(v), 4), 平均=round(float(np.mean(v)), 4))
    summ["読み分け"] = {"反証の得点": {"追加なし": rng("追加なし", "反"), "相反": rng("相反", "反")}, "支持の得点": {"追加なし": rng("追加なし", "支"), "相反": rng("相反", "支")}}
    mn = lambda c: [min(r[c][p + "支"], r[c][p + "反"]) for r in rows for p in "甲乙"]
    a, b = mn("追加なし"), mn("相反"); summ["読み分け"]["支持と反証の小さい方"] = {"追加なし": dict(最小=round(min(a), 4), 最大=round(max(a), 4)), "相反": dict(最小=round(min(b), 4), 最大=round(max(b), 4)), "重なり": bool(max(a) >= min(b)), "間": round(min(b) - max(a), 4)}
    # 片側だけの証拠（甲支持乙反証）での甲の反証、乙の支持も添える
    summ["片側の時の反対の記号"] = {"甲の反証": round(A(lambda r: r["甲支持乙反証"]["甲反"]), 4), "乙の支持": round(A(lambda r: r["甲支持乙反証"]["乙支"]), 4)}
    worst = sorted(rows, key=lambda r: min(min(r["相反"][p + "支"], r["相反"][p + "反"]) - min(r["追加なし"][p + "支"], r["追加なし"][p + "反"]) for p in "甲乙"))[:3]
    summ["読み分けの差が小さい例"] = [dict(種=r["種"], 組=r["組"], 順=r["順"], 追加なし={k: round(r["追加なし"][k], 3) for k in ("甲支", "甲反", "乙支", "乙反")}, 相反={k: round(r["相反"][k], 3) for k in ("甲支", "甲反", "乙支", "乙反")}) for r in worst]
    out["枠"][frame] = dict(まとめ=summ, 行=rows); print(frame, json.dumps(summ, ensure_ascii=False))
json.dump(out, open("/mnt/project-files/kotoyui_results/order76/result.json", "w"), ensure_ascii=False, indent=1)
