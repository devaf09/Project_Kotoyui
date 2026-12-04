"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #210・#214、固定点 = #215）: 302 行の合成資料で、根拠の行を探せるか（148 節、作り物）。

資料 = 正解行 T、通常行 N（競合ありでは同じ位置を競合行 C に交換）、無関係な 300 行 F（15 地点 × 20 掲示）。文は研究担当が書いた読み出し専用の物で、
リポジトリには入れない（外の JSON を渡す。部品と numbers には行 ID と数だけ）。
条件 8 つ = 距離（近 = F→T→N / 遠 = T→F→N）× 競合（無 / 有）× 問い（1 / 2）。候補は毎回 302 行、問いは候補に入れない。
列: (ア) S = 行ごとに別の鍵（重ねない）。(ウ) G = 共通の文字 2-gram の数。
    (イ) 別欄 = 1 本に重ねる: 記憶 = Σ 行の鍵 × 並び順の位置の記号の波。読み出し = 位置ごとに Re⟨問いの鍵 × 位置の波, 記憶⟩ / 次元。外から渡す物 = 位置の波 302 本。
首位同点は保留（先頭行で決めない）。答え（貸し手の名前）は今回の部品では未評価。乱数なし。読み出しだけで、更新は無い。
順序を使わない (ア)(ウ) で近 / 遠 の点が同じなのは動作確認で、距離による忘却を測った事には成らない。
"""
from __future__ import annotations

import json

import numpy as np

import i49zzzs_bind_state as SB
import i49zzzzz_reread_context as C

DIMS = 1024
COLS = ("ア S 行ごとの鍵", "ウ G 文字二つ組", "イ 1 本に重ねる（別欄）")
DIST = ("近 F→T→N", "遠 T→F→N")
RIVAL = ("競合無", "競合有")


def book(data, dist, rival):
    """→ [(行 ID, 文)]（並び順）。"""
    f = [(f"F{i + 1:03d}", x) for i, x in enumerate(data["F"])]
    t = ("T", data["T"])
    x = ("C", data["C"]) if rival == RIVAL[1] else ("N", data["N"])
    return f + [t, x] if dist == DIST[0] else [t] + f + [x]


def scores(col, rows, query, pos):
    """→ {行 ID: 点}。"""
    if col == COLS[1]:
        g = C.grams(query)
        return {i: float(len(C.grams(x) & g)) for i, x in rows}
    qk = C.wave(query, DIMS)
    if col == COLS[0]:
        return {i: C.near(C.wave(x, DIMS), qk, DIMS) for i, x in rows}
    m = np.zeros(DIMS, dtype=np.complex64)
    for p, (_, x) in enumerate(rows):
        m = (m + C.wave(x, DIMS) * pos[p]).astype(np.complex64)
    return {i: float(np.real(np.vdot(qk * pos[p], m)) / np.float32(DIMS)) for p, (i, _) in enumerate(rows)}


def judge(sc, target="T"):
    top = max(sc.values())
    tops = [i for i, v in sc.items() if v == top]
    other = max(v for i, v in sc.items() if i != target)
    kind = "同点保留" if len(tops) > 1 else ("単独正解" if tops[0] == target else "誤選択")
    order = sorted(sc.items(), key=lambda kv: -kv[1])
    return dict(区分=kind, 首位=tops[:5], 首位の数=len(tops), T_の点=sc[target], T_の順位=1 + sum(v > sc[target] for v in sc.values()),
                T_と同じ点の別の行=sum(v == sc[target] for v in sc.values()) - 1, T_引く最強の別の行=sc[target] - other,
                通常行か競合行の点={i: sc[i] for i in ("N", "C") if i in sc}, 上位五つ=[(i, round(v, 4)) for i, v in order[:5]])


def measure(data):
    pos = SB.waves(302, DIMS)
    out = dict(候補の数=302, 目安="均等に 1 行を選ぶと 1/302", 条件={}, 動作確認={}, 上限確認={}, まとめ={})
    keep = {}
    for rival in RIVAL:
        for qname, q in data["問い"].items():
            for dist in DIST:
                rows = book(data, dist, rival)
                assert len(rows) == 302
                for col in COLS:
                    sc = scores(col, rows, q, pos)
                    keep[(col, rival, qname, dist)] = sc
                    out["条件"][f"{col}・{dist}・{rival}・{qname}"] = judge(sc)
            for col in COLS:
                a, b = keep[(col, rival, qname, DIST[0])], keep[(col, rival, qname, DIST[1])]
                out["動作確認"][f"{col}・{rival}・{qname}"] = dict(近と遠で行ごとの点の最大絶対差=float(max(abs(a[i] - b[i]) for i in a)), T_の点の差_近引く遠=float(a["T"] - b["T"]))
    for dist in DIST:
        rows = book(data, dist, RIVAL[1])
        for col in COLS:
            j = judge(scores(col, rows, data["T"], pos))
            out["上限確認"][f"{col}・{dist}・{RIVAL[1]}"] = dict(T_の順位=j["T_の順位"], 区分=j["区分"], T_の点=j["T_の点"], T_引く最強の別の行=j["T_引く最強の別の行"])
    for col in COLS:
        sel = [v for k, v in out["条件"].items() if k.startswith(col)]
        out["まとめ"][col] = dict(単独正解=sum(v["区分"] == "単独正解" for v in sel), 誤選択=sum(v["区分"] == "誤選択" for v in sel), 同点保留=sum(v["区分"] == "同点保留" for v in sel),
                               T_の順位=[v["T_の順位"] for v in sel], 条件の数=len(sel))
    names = [n for n in data["人名"] if n in data["T"]]
    out["答えの列"] = dict(評価="今回の部品では未評価", 正解行に含まれる人名候補の数=len(names), 人名候補の数=len(data["人名"]), 役割の選択出力="無し")
    out["保存量_バイト"] = {COLS[0]: dict(行の鍵=302 * 8192), COLS[1]: dict(行の文=sum(len(x.encode("utf-8")) for _, x in book(data, DIST[0], RIVAL[0]))),
                       COLS[2]: dict(記憶=8192, 位置の波の表=302 * 8192)}
    return out


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
