"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #194 の (c)、固定点 = #196）: 波から対象の寄与を引く算術の確認（143 節、作り物。既定への組込み・新しい閾値・翌日の効果は扱わない）。

記憶の波: M = Σ（読んだ発話ごと）重み × 点の大きさ × 記録の鍵 × 側の波。
  記録の鍵 = その記録の初日の問いの文の text_key（1024 次元、complex64）。側の波 = 2 つの作業の記号の波（bind_state の waves）。
  読み出し = Re(vdot(鍵 × 側, M)) / 次元 を 2 つの側で出し、大きい側を取る。数値参照 = 現在の点差 ア を側ごとの和に分けた物。
固定: 入力順 = 記録の順 → 発話の順、正規化 = 次元で割るだけ、精度 = complex64 / float32（途中で float64 に上げない）。
比べ: (i) 全部を足した波から、対象の元の寄与を一度だけ引いた波 / (ii) 対象の寄与を 0 にして同じ順序で残りを足し直した波 / 数値参照。
場面 = 142 節の Z の「基本」と、その後の 139 節の 6 入力（Z の既読）。出典と寄与は Z と同じ物を渡す。
手で置いた値: 鍵にする文（初日の問い）、側の波の作り、次元 1024。乱数は使わない。
"""
from __future__ import annotations

import numpy as np

import i49zzzs_bind_state as SB
import i49zzzzz_reflect as F
import i49zzzzz_reread_context as C
import i49zzzzz_rollback as B
import i49zzzzz_rollback4 as R4

DIMS = 1024
SCENES = ("基本",) + B.INPUTS


def _parts(s, recs, toks):
    """→ [(記録, 番号, 側 0/1, 大きさ)]（記録の順 → 発話の順。点が 0 の発話は入れない）。側 0 = 1 つ目の作業。"""
    out = []
    for cid in recs:
        for n in recs[cid]["読んだ番号"]:
            d = F._diff([toks[n]], s["mem"], F.DAY1_TASKS)
            if d != 0:
                out.append((cid, n, 0 if d > 0 else 1, abs(d)))
    return out


def _build(parts, keys, sides, weights):
    m = np.zeros(DIMS, dtype=np.complex64)
    for cid, n, side, mag in parts:
        w = np.float32(weights.get(cid, {}).get(n, 1.0)) * np.float32(mag)
        m = (m + w * keys[cid] * sides[side]).astype(np.complex64)
    return m


def _read(m, keys, sides, cid):
    return [float(np.real(np.vdot(keys[cid] * sides[k], m)) / np.float32(DIMS)) for k in (0, 1)]


def _ref(parts, weights, cid):
    v = [0.0, 0.0]
    for c, n, side, mag in parts:
        if c == cid:
            v[side] += float(np.float32(weights.get(c, {}).get(n, 1.0)) * np.float32(mag))
    return v


def _pick(v):
    return None if v[0] == v[1] else (0 if v[0] > v[1] else 1)


KEYS = ("問い鍵", "ID 鍵")


def make_keys(s, kind=KEYS[0]):
    """記録の鍵。問い鍵 = 初日の問いの文の text_key。ID 鍵 = 記録ごとに別の記号の波（waves の 3 番目から。1・2 番目は側の波）。"""
    if kind == KEYS[0]:
        return {c: C.wave(s["texts"][c][0], DIMS) for c in s["rec1"]}
    w = SB.waves(len(s["rec1"]), DIMS, skip=2)
    return {c: w[i] for i, c in enumerate(s["rec1"])}


def measure(kind=KEYS[0]):
    s = R4._setup()
    weights, _ = R4.z_start(s)
    keys = make_keys(s, kind)
    sides = SB.waves(2, DIMS)
    overlap = {f"{a}×{b}": round(C.near(keys[a], keys[b], DIMS), 4) for i, a in enumerate(keys) for b in list(keys)[i + 1:]}
    out = dict(鍵の重なり=overlap, 側の波の重なり=round(float(np.real(np.vdot(sides[0], sides[1])) / DIMS), 4), 場面={})
    worst, flips_sub_re, flips_wave_ref, n_cells = 0.0, 0, 0, 0
    d_target, d_other = [], []
    for scene in SCENES:
        if scene == SCENES[0]:
            recs, toks = s["rec1"], s["base"]
        else:
            feed = s["later"] + B.new_inputs(scene, s["later"], s["rec1"])
            toks = dict(s["base"], **{u["番号"]: u["語の並び"] for u in feed})
            recs, _, _ = F.reflect(s["rec1"], s["conv"], feed, s["mem"], F.DAY1_TASKS)
        parts = _parts(s, recs, toks)
        full = _build(parts, keys, sides, {})
        sub = full.copy()
        for cid, n, side, mag in parts:                      # (i) 対象の元の寄与を一度だけ引く
            if n in weights.get(cid, {}):
                sub = (sub - np.float32(mag) * keys[cid] * sides[side]).astype(np.complex64)
        re = _build(parts, keys, sides, weights)             # (ii) 対象の寄与を 0 にして同じ順序で足し直す
        res = float(np.max(np.abs(sub - re)))
        worst = max(worst, res)
        rows = {}
        for cid in recs:
            r_full, r_sub, r_re, ref = _read(full, keys, sides, cid), _read(sub, keys, sides, cid), _read(re, keys, sides, cid), _ref(parts, weights, cid)
            tie = ref[0] == ref[1]
            n_cells += 1
            flips_sub_re += _pick(r_sub) != _pick(r_re)
            if not tie:
                flips_wave_ref += _pick(r_sub) != _pick(ref)
            change = [r_sub[k] - r_full[k] for k in (0, 1)]
            (d_target if cid in weights else d_other).append(max(abs(c) for c in change))
            rows[cid] = dict(対象=cid in weights, 全部=[round(v, 4) for v in r_full], 引いた=[round(v, 4) for v in r_sub], 足し直した=[round(v, 4) for v in r_re],
                             数値参照=ref, 変化=[round(c, 4) for c in change], 数値参照が同点=tie)
        out["場面"][scene] = dict(最大残差=res, 記録ごと=rows)
    out["まとめ"] = dict(記録の数=n_cells, 最大残差=worst, 引いた波と足し直した波で側が違う=int(flips_sub_re), 波と数値参照で側が違う=int(flips_wave_ref),
                      対象の読み出しの変化の最大=round(max(d_target), 4), 対象の読み出しの変化の最小=round(min(d_target), 4), 非対象の読み出しの変化の最大=round(max(d_other), 4))
    # 重複した反証で 2 回引いた時（基本の場面）
    parts = _parts(s, s["rec1"], s["base"])
    full = _build(parts, keys, sides, {})
    twice = full.copy()
    for _ in range(2):
        for cid, n, side, mag in parts:
            if n in weights.get(cid, {}):
                twice = (twice - np.float32(mag) * keys[cid] * sides[side]).astype(np.complex64)
    once_ref = {c: _ref(parts, weights, c) for c in weights}
    out["二回引いた時"] = {c: dict(読み出し=[round(v, 4) for v in _read(twice, keys, sides, c)], 数値参照_一回=once_ref[c], 側=_pick(_read(twice, keys, sides, c)), 数値参照の側=_pick(once_ref[c])) for c in weights}
    # 数値参照が同点に成る場面（寄与 1/2、基本）は別掲
    half = {c: {n: 0.5 for n in v} for c, v in weights.items()}
    m_half = _build(parts, keys, sides, half)
    sub_half = full.copy()
    for cid, n, side, mag in parts:
        if n in half.get(cid, {}):
            sub_half = (sub_half - np.float32(0.5) * np.float32(mag) * keys[cid] * sides[side]).astype(np.complex64)
    out["同点の別掲（寄与 1/2）"] = {c: dict(数値参照=_ref(parts, half, c), 足し直した=[round(v, 4) for v in _read(m_half, keys, sides, c)], 引いた=[round(v, 4) for v in _read(sub_half, keys, sides, c)],
                                    足し直した側=_pick(_read(m_half, keys, sides, c)), 引いた側=_pick(_read(sub_half, keys, sides, c)),
                                    差=round(_read(m_half, keys, sides, c)[0] - _read(m_half, keys, sides, c)[1], 4)) for c in half}
    out["同点の最大残差"] = float(np.max(np.abs(m_half - sub_half)))
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(measure(), ensure_ascii=False, indent=1, default=str))
