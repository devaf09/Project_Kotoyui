"""I49zzzzz P0-B（研究担当の指定 = 掲示板 #181・#201、固定点 = #202）: 同じ入力・候補・判定で、表し方だけを替える（145 節、作り物）。

入力・設問・判定（全列で同じ）: 143 節の 7 場面 × 4 記録 = 28 設問 + 数値同点 2 設問（別集計）。出典と寄与は 142 節の Z（寄与 0）。
  設問 = その記録の 2 つの側のどちらが大きいか。判定 = 生得点の大きい側、完全に等しければ同点。同点処理 = 保留。個別参照 = 現在の点差 ア（側ごとの和）。
列:
  C  複素位相 complex64 × 1024（8192 バイト）、問い鍵、4 記録を 1 本に重ねる（143 節と同じ）。
  C' 検算: C と同じ演算を、実部と虚部を別の float32 配列に分けて行う。
  R  実数 float32 × 2048（8192 バイト、主比較）。R' = 実数 float32 × 1024（同じ次元数の別欄）。
     文字 2-gram（重み 1）→ 成分ごとの符号（cos(2π × frac(√(n+2) × 黄金比 × (d+1)^3)) の符号。乱数種なし）→ 和の符号（±1、0 は +1）。
     側 = 記号 2 つの波の実部の符号。束ね = 成分ごとの積。読み出し = 内積 / 次元。表現と束ね方が C と同時に違う（方式全体の差）。
  S  重ね合わせなし: 問い鍵のまま記録ごとに別の波に保存。S-外 = 読む位置を外から指定 / S-鍵 = 設問の問い鍵と各記録の鍵の近さが最大の位置を自分で選ぶ。
  X  位相対応を崩す対照: 保存は C のまま。読出し側だけ、鍵の成分の並びを固定置換（成分 i → frac(i × 黄金比) の小さい順）。
  G  文字二つ組: 波を使わない。設問の文と各記録の問いの文の共通 2-gram の数が最大の記録を選び、その記録の側ごとの和の表を読む。
  ID 複素位相 + ID 鍵（正しい記録の ID を外から渡した列）。
乱数は使わない。保存量は 記憶 / 鍵表 / 側の表 / 索引 / 一時領域 を別々に数える。時間は 28 設問の保存 + 読み出しを繰り返した中央値、ピークは tracemalloc。
"""
from __future__ import annotations

import statistics
import time
import tracemalloc

import numpy as np

import i49zzzs_bind_state as SB
import i49zzzzz_reflect as F
import i49zzzzz_reread_context as C
import i49zzzzz_rollback as B
import i49zzzzz_rollback4 as R4
import i49zzzzz_rollback5 as R5

COLS = ("C 複素位相 1024", "C' 実部と虚部に分けた検算", "R 実数 2048", "R' 実数 1024", "S-外 重ねない・位置を外から", "S-鍵 重ねない・位置を鍵で選ぶ",
        "X 位相対応を崩す", "G 文字二つ組", "ID 複素位相・ID 鍵")
EXTERNAL = {COLS[4]: "読む記録の位置を外から指定", COLS[8]: "正しい記録の ID を外から指定"}
TIE_SCENE = "同点（寄与 1/2、基本）"
REPEATS = 200
PHI = SB.PHI


def questions():
    """→ (s, [dict(場面, 記録, parts, weights, 数値参照)])。parts は場面ごとの全部の記入（4 記録分）。"""
    s = R4._setup()
    weights, _ = R4.z_start(s)
    half = {c: {n: 0.5 for n in v} for c, v in weights.items()}
    qs = []
    for scene in R5.SCENES + (TIE_SCENE,):
        tie = scene == TIE_SCENE
        if scene == R5.SCENES[0] or tie:
            recs, toks = s["rec1"], s["base"]
        else:
            feed = s["later"] + B.new_inputs(scene, s["later"], s["rec1"])
            toks = dict(s["base"], **{u["番号"]: u["語の並び"] for u in feed})
            recs, _, _ = F.reflect(s["rec1"], s["conv"], feed, s["mem"], F.DAY1_TASKS)
        w = half if tie else weights
        parts = [(c, side, float(np.float32(w.get(c, {}).get(n, 1.0)) * np.float32(mag))) for c, n, side, mag in R5._parts(s, recs, toks)]
        parts = [p for p in parts if p[2] != 0.0]
        for cid in recs:
            if tie and cid not in w:
                continue
            ref = [sum(a for c, j, a in parts if c == cid and j == k) for k in (0, 1)]
            qs.append(dict(場面=scene, 記録=cid, parts=parts, 数値参照=ref, 同点の設問=tie))
    return s, qs


def real_key(text, dims):
    t = "".join(text.split())
    acc = np.zeros(dims, dtype=np.float32)
    d = (np.arange(dims, dtype=np.float64) + 1.0) ** SB.POWER
    for i in range(len(t) - 1):
        n = 0
        for ch in t[i:i + 2]:
            n = (n * 65536 + ord(ch)) % SB.GRAM_MOD
        acc += np.where(np.cos(2 * np.pi * ((((np.sqrt(float(n + 2)) * PHI) % 1.0) * d) % 1.0)) >= 0, 1.0, -1.0).astype(np.float32)
    return np.where(acc >= 0, 1.0, -1.0).astype(np.float32)


def tables(s):
    ids = list(s["rec1"])
    text = {c: s["texts"][c][0] for c in ids}
    t = dict(ids=ids, text=text, grams={c: C.grams(text[c]) for c in ids})
    t["ck"] = {c: C.wave(text[c], 1024) for c in ids}
    t["cs"] = SB.waves(2, 1024)
    idw = SB.waves(len(ids), 1024, skip=2)
    t["idk"] = {c: idw[i] for i, c in enumerate(ids)}
    perm = np.argsort((np.arange(1024) * PHI) % 1.0, kind="stable")
    t["xk"] = {c: t["ck"][c][perm] for c in ids}
    for dims in (2048, 1024):
        t[f"rk{dims}"] = {c: real_key(text[c], dims) for c in ids}
        t[f"rs{dims}"] = np.where(np.real(SB.waves(2, dims)) >= 0, 1.0, -1.0).astype(np.float32)
    return t


def score(col, t, q):
    """1 設問の保存 + 読み出し。→ [側 1 の生得点, 側 2 の生得点]。"""
    cid, parts = q["記録"], q["parts"]
    if col in (COLS[0], COLS[6], COLS[8]):
        keys = t["idk"] if col == COLS[8] else t["ck"]
        m = np.zeros(1024, dtype=np.complex64)
        for c, j, a in parts:
            m = (m + np.float32(a) * keys[c] * t["cs"][j]).astype(np.complex64)
        rk = t["xk"][cid] if col == COLS[6] else keys[cid]
        return [float(np.real(np.vdot(rk * t["cs"][k], m)) / np.float32(1024)) for k in (0, 1)]
    if col == COLS[1]:
        mr, mi = np.zeros(1024, dtype=np.float32), np.zeros(1024, dtype=np.float32)
        for c, j, a in parts:
            kr, ki, sr, si = t["ck"][c].real, t["ck"][c].imag, t["cs"][j].real, t["cs"][j].imag
            mr = (mr + np.float32(a) * (kr * sr - ki * si)).astype(np.float32)
            mi = (mi + np.float32(a) * (kr * si + ki * sr)).astype(np.float32)
        out = []
        for k in (0, 1):
            kr, ki, sr, si = t["ck"][cid].real, t["ck"][cid].imag, t["cs"][k].real, t["cs"][k].imag
            br, bi = kr * sr - ki * si, kr * si + ki * sr
            out.append(float((np.dot(br, mr) + np.dot(bi, mi)) / np.float32(1024)))
        return out
    if col in (COLS[2], COLS[3]):
        dims = 2048 if col == COLS[2] else 1024
        keys, sides = t[f"rk{dims}"], t[f"rs{dims}"]
        m = np.zeros(dims, dtype=np.float32)
        for c, j, a in parts:
            m = (m + np.float32(a) * keys[c] * sides[j]).astype(np.float32)
        return [float(np.dot(keys[cid] * sides[k], m) / np.float32(dims)) for k in (0, 1)]
    if col in (COLS[4], COLS[5]):
        store = {c: np.zeros(1024, dtype=np.complex64) for c in t["ids"]}
        for c, j, a in parts:
            store[c] = (store[c] + np.float32(a) * t["ck"][c] * t["cs"][j]).astype(np.complex64)
        slot = cid
        if col == COLS[5]:
            qk = C.wave(t["text"][cid], 1024)
            sims = [C.near(t["ck"][c], qk, 1024) for c in t["ids"]]
            slot = t["ids"][int(np.argmax(sims))]
        return [float(np.real(np.vdot(t["ck"][slot] * t["cs"][k], store[slot])) / np.float32(1024)) for k in (0, 1)]
    # G 文字二つ組
    table = {c: [0.0, 0.0] for c in t["ids"]}
    for c, j, a in parts:
        table[c][j] += a
    g = C.grams(t["text"][cid])
    n = [len(t["grams"][c] & g) for c in t["ids"]]
    return list(table[t["ids"][int(np.argmax(n))]])


def storage(col, t):
    """保存量（バイト）。→ dict(記憶, 鍵表, 側の表, 索引, 一時領域)。"""
    n = len(t["ids"])
    if col in (COLS[0], COLS[6], COLS[8]):
        return dict(記憶=8192, 鍵表=8192 * n + (8192 * n if col == COLS[6] else 0), 側の表=8192 * 2, 索引=0, 一時領域=8192)
    if col == COLS[1]:
        return dict(記憶=4096 * 2, 鍵表=8192 * n, 側の表=8192 * 2, 索引=0, 一時領域=4096 * 2)
    if col == COLS[2]:
        return dict(記憶=8192, 鍵表=8192 * n, 側の表=8192 * 2, 索引=0, 一時領域=8192)
    if col == COLS[3]:
        return dict(記憶=4096, 鍵表=4096 * n, 側の表=4096 * 2, 索引=0, 一時領域=4096)
    if col in (COLS[4], COLS[5]):
        return dict(記憶=8192 * n, 鍵表=8192 * n, 側の表=8192 * 2, 索引=0 if col == COLS[5] else 8 * n, 一時領域=8192)
    text = sum(len(t["text"][c].encode("utf-8")) for c in t["ids"])
    return dict(記憶=8 * 2 * n, 鍵表=text, 側の表=0, 索引=0, 一時領域=0)


def _pick(v):
    return None if v[0] == v[1] else (0 if v[0] > v[1] else 1)


def measure(timing=True):
    s, qs = questions()
    t = tables(s)
    main = [q for q in qs if not q["同点の設問"]]
    ties = [q for q in qs if q["同点の設問"]]
    out = dict(設問=len(main), 同点の設問=len(ties), 列={})
    base = {}
    for col in COLS:
        rows, changed, n_tie = [], [], 0
        for q in main:
            v = score(col, t, q)
            p, r = _pick(v), _pick(q["数値参照"])
            n_tie += p is None
            if p != r:
                changed.append(f"{q['場面'].split(' ')[0]}・{q['記録']}")
            rows.append(dict(場面=q["場面"], 記録=q["記録"], 生得点=[round(x, 4) for x in v], 順位=[1, 2] if p == 0 else ([2, 1] if p == 1 else [1, 1]), 数値参照=q["数値参照"], 変わった=p != r))
        tie_rows = []
        for q in ties:
            v = score(col, t, q)
            tie_rows.append(dict(記録=q["記録"], 生得点=[round(x, 4) for x in v], 差=float(v[0] - v[1]), 側=_pick(v), 同点処理後="保留" if _pick(v) is None else f"側 {_pick(v) + 1} を取る（個別参照は同点）"))
        scores = np.array([r["生得点"] for r in rows])
        if col == COLS[0]:
            base = {(r["場面"], r["記録"]): r["生得点"] for r in rows}
        res = dict(外から渡した情報=EXTERNAL.get(col, "なし"), 保存量=storage(col, t), 判定が変わった=len(changed), 変わった設問=changed, 完全な同点=n_tie,
                   得点の大きさの最大=round(float(np.max(np.abs(scores))), 4), 同点の設問=tie_rows, 行=rows)
        res["保存量"]["合計"] = sum(res["保存量"].values())
        if timing:
            def run():
                for q in main:
                    score(col, t, q)
            ts = []
            for _ in range(REPEATS):
                t0 = time.perf_counter()
                run()
                ts.append(time.perf_counter() - t0)
            tracemalloc.start()
            run()
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            res["時間_28 設問の中央値_ミリ秒"] = round(statistics.median(ts) * 1000, 3)
            res["ピーク_バイト"] = int(peak)
        out["列"][col] = res
    ids = t["ids"]
    pairs = [(a, b) for i, a in enumerate(ids) for b in ids[i + 1:]]
    out["鍵の重なり"] = {   # 報告だけ（判定には使わない）
        "複素・問い鍵": {f"{a}×{b}": round(C.near(t["ck"][a], t["ck"][b], 1024), 4) for a, b in pairs},
        "実数 2048": {f"{a}×{b}": round(float(np.dot(t["rk2048"][a], t["rk2048"][b]) / 2048), 4) for a, b in pairs},
        "実数 1024": {f"{a}×{b}": round(float(np.dot(t["rk1024"][a], t["rk1024"][b]) / 1024), 4) for a, b in pairs},
        "側の波（複素）": round(float(np.real(np.vdot(t["cs"][0], t["cs"][1])) / 1024), 4),
        "側（実数 2048）": round(float(np.dot(t["rs2048"][0], t["rs2048"][1]) / 2048), 4),
        "側（実数 1024）": round(float(np.dot(t["rs1024"][0], t["rs1024"][1]) / 1024), 4),
    }
    c0, c1 = out["列"][COLS[0]]["行"], out["列"][COLS[1]]["行"]
    out["C と C' の得点の最大差"] = float(max(abs(a["生得点"][k] - b["生得点"][k]) for a, b in zip(c0, c1) for k in (0, 1)))
    out["実行条件"] = "クラウドの Linux コンテナ、Python + numpy、1 スレッド。時間とピークは環境で変わる（数は numbers に残すが試験では固定しない）。"
    return out


if __name__ == "__main__":
    import json
    r = measure()
    print(json.dumps({c: {k: v for k, v in x.items() if k != "行"} for c, x in r["列"].items()}, ensure_ascii=False, indent=1))
