"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #198、固定点 = #199）: 記録の鍵だけを替えて、波の読み出しの漏れを項ごとに分ける（144 節、作り物。算術だけ）。

替える物: 記録の鍵（問い鍵 = 初日の問いの文の text_key / ID 鍵 = 記録ごとに別の記号の波）。ID 鍵は「正しい記録が既知」の参照条件。
固定: 出典、寄与、入力順、精度（complex64 / float32）、側の波、次元 1024、場面（143 節の 7 場面 × 4 記録）。
各読み出し（記録 r・側 k）を、書いた項（記録 c・側 j・記入量 a）ごとの 内積（鍵 r × 側 k と 鍵 c × 側 j、実部 / 次元）× a の和に分ける:
  自分の項（c = r, j = k）/ 別の記録の同じ側（c ≠ r, j = k）/ 同じ記録の反対側（c = r, j ≠ k）/ 別の記録の反対側（c ≠ r, j ≠ k）。
順位が合う様に鍵を選び直す事、閾値の追加はしない。乱数は使わない。
"""
from __future__ import annotations

import numpy as np

import i49zzzs_bind_state as SB
import i49zzzzz_reflect as F
import i49zzzzz_rollback as B
import i49zzzzz_rollback4 as R4
import i49zzzzz_rollback5 as R5

TERMS = ("自分の項", "別の記録の同じ側", "同じ記録の反対側", "別の記録の反対側")


def gram(keys, sides):
    """「記録の鍵 × 側」8 本どうしの内積（実部 / 次元）。→ (名前の並び, 行列)。"""
    names = [(c, k) for c in keys for k in (0, 1)]
    vecs = [keys[c] * sides[k] for c, k in names]
    g = np.array([[float(np.real(np.vdot(a, b)) / np.float32(R5.DIMS)) for b in vecs] for a in vecs], dtype=np.float64)
    return names, g


def split(parts, weights, names, g, cid, side):
    """読み出し（cid・side）を項ごとの 内積 × 記入量 に分ける。→ {項: 和}。"""
    out = dict.fromkeys(TERMS, 0.0)
    i = names.index((cid, side))
    for c, n, j, mag in parts:
        a = float(np.float32(weights.get(c, {}).get(n, 1.0)) * np.float32(mag))
        if a == 0.0:
            continue
        t = TERMS[(0 if c == cid else 1) + (0 if j == side else 2)]
        out[t] += a * float(g[i][names.index((c, j))])
    return out


def measure_kind(kind):
    s = R4._setup()
    weights, _ = R4.z_start(s)
    keys = R5.make_keys(s, kind)
    sides = SB.waves(2, R5.DIMS)
    names, g = gram(keys, sides)
    ids = list(keys)
    key_overlap = {f"{a}×{b}": round(float(np.real(np.vdot(keys[a], keys[b])) / R5.DIMS), 4) for i, a in enumerate(ids) for b in ids[i + 1:]}
    g = g.tolist()
    off = [abs(g[i][j]) for i in range(len(names)) for j in range(len(names)) if i != j]
    same_side = [abs(g[i][j]) for i, (c, k) in enumerate(names) for j, (c2, k2) in enumerate(names) if c != c2 and k == k2]
    opp_same = [abs(g[i][j]) for i, (c, k) in enumerate(names) for j, (c2, k2) in enumerate(names) if c == c2 and k != k2]
    opp_other = [abs(g[i][j]) for i, (c, k) in enumerate(names) for j, (c2, k2) in enumerate(names) if c != c2 and k != k2]
    base = R5.measure(kind)
    rows, worst = [], 0.0
    half = {c: {n: 0.5 for n in v} for c, v in weights.items()}
    for scene in R5.SCENES + ("同点（寄与 1/2、基本）",):
        tie_scene = scene not in R5.SCENES
        if scene == R5.SCENES[0] or tie_scene:
            recs, toks = s["rec1"], s["base"]
        else:
            feed = s["later"] + B.new_inputs(scene, s["later"], s["rec1"])
            toks = dict(s["base"], **{u["番号"]: u["語の並び"] for u in feed})
            recs, _, _ = F.reflect(s["rec1"], s["conv"], feed, s["mem"], F.DAY1_TASKS)
        w = half if tie_scene else weights
        parts = R5._parts(s, recs, toks)
        m = R5._build(parts, keys, sides, w)
        for cid in recs:
            if tie_scene and cid not in w:
                continue
            read, ref = R5._read(m, keys, sides, cid), R5._ref(parts, w, cid)
            sp = [split(parts, w, names, g, cid, k) for k in (0, 1)]
            rebuilt = [sum(sp[k].values()) for k in (0, 1)]
            res = max(abs(rebuilt[k] - read[k]) for k in (0, 1))
            worst = max(worst, res)
            tie = ref[0] == ref[1]
            rows.append(dict(場面=scene, 記録=cid, 数値参照=ref, 読み出し=[round(v, 4) for v in read], 項=[{t: round(v, 4) for t, v in sp[k].items()} for k in (0, 1)],
                             再現の残差=float(res), 数値参照が同点=tie, 側が違う=(not tie) and R5._pick(read) != R5._pick(ref), 波の側=R5._pick(read), 差=round(read[0] - read[1], 4)))
    return dict(鍵の重なり=key_overlap, 八本の内積=dict(名前=[f"{c}・側{k + 1}" for c, k in names], 行列=[[round(v, 4) for v in r] for r in g],
                                          非対角の最大=round(max(off), 4), 別の記録の同じ側の最大=round(max(same_side), 4), 同じ記録の反対側の最大=round(max(opp_same), 4), 別の記録の反対側の最大=round(max(opp_other), 4)),
                まとめ=dict(base["まとめ"], 再現の最大残差=float(worst), 側が違う=sum(r["側が違う"] for r in rows if r["場面"] in R5.SCENES)),
                同点=[r for r in rows if r["数値参照が同点"]], 行=rows)


def measure():
    out = {k: measure_kind(k) for k in R5.KEYS}
    flips = [(r["場面"], r["記録"]) for r in out[R5.KEYS[0]]["行"] if r["側が違う"]]
    out["問い鍵で側が違った記録を 2 つの鍵で"] = [dict(場面=sc, 記録=cid, **{k: next(dict(読み出し=r["読み出し"], 項=r["項"], 側が違う=r["側が違う"], 数値参照=r["数値参照"]) for r in out[k]["行"] if (r["場面"], r["記録"]) == (sc, cid)) for k in R5.KEYS})
                                 for sc, cid in flips]
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(measure(), ensure_ascii=False, indent=1, default=str))
