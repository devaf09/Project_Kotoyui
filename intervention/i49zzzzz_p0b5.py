"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #217、固定点 = #218）: 行の検索が効く範囲を確かめる小さい追試 2 つ（149 節、作り物）。

① 語の一致が乏しい問い 3: 148 節の資料（遠 T→F→N、競合無 / 有）に、共通する連続 2 文字が残らない言い換えの問いを当てる。
② 読む順だけで正解が変わる対: 「最初」の文字を含まない行 U・V（貸し手だけが違う）を、U→F→V と V→F→U の順に置き、148 節の問い 1 を尋ねる。
   根拠の行の正解は順に U・V（本文中で先に出た方）。問いも候補の文も両方の版で同じ。二方向の比べは 1 対で、独立 2 問とは数えない。
検索は 148 節の (ア) S と (ウ) G のまま（302 行、首位同点は保留）。文は研究担当の物で、リポジトリには入れない（行 ID と数だけ）。
答え（貸し手の名前）は今回の部品では未評価。乱数なし。読み出しだけで、更新は無い。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_reread_context as C

COLS = B4.COLS[:2]
ORDERS = ("U→F→V", "V→F→U")


def _overlap(rows, query):
    g = C.grams(query)
    n = {i: len(C.grams(x) & g) for i, x in rows}
    return dict(行ごとの数={i: v for i, v in n.items() if not i.startswith("F")}, 無関係な行の最大=max(v for i, v in n.items() if i.startswith("F")),
                一つ以上重なる無関係な行=sum(v > 0 for i, v in n.items() if i.startswith("F")))


def measure(data, extra):
    out = dict(候補の数=302, 問い3={}, 順の対={})
    for rival in B4.RIVAL:
        rows = B4.book(data, B4.DIST[1], rival)
        res = {col: B4.judge(B4.scores(col, rows, extra["問い3"], None)) for col in COLS}
        res["共通の文字二つ組"] = _overlap(rows, extra["問い3"])
        out["問い3"][rival] = res
    f = [(f"F{i + 1:03d}", x) for i, x in enumerate(data["F"])]
    q = data["問い"]["問い1"]
    keep = {}
    for order in ORDERS:
        first, last = order[0], order[-1]
        rows = [(first, extra[first])] + f + [(last, extra[last])]
        assert len(rows) == 302
        res = {}
        for col in COLS:
            sc = B4.scores(col, rows, q, None)
            keep[(order, col)] = sc
            j = B4.judge(sc, target=first)
            res[col] = dict(正解の行=first, 区分=j["区分"], 首位=j["首位"], 首位の数=j["首位の数"], 正解の順位=j["T_の順位"], 正解と同じ点の別の行=j["T_と同じ点の別の行"],
                            正解引く最強の別の行=j["T_引く最強の別の行"], U_の点=sc["U"], V_の点=sc["V"], 無関係な行の最大=max(v for i, v in sc.items() if i.startswith("F")))
        out["順の対"][order] = res
    for col in COLS:
        a, b = keep[(ORDERS[0], col)], keep[(ORDERS[1], col)]
        out["順の対"][f"{col}・まとめ"] = dict(二つの版で行ごとの点の最大絶対差=float(max(abs(a[i] - b[i]) for i in a)),
                                         両方向で単独正解=all(out["順の対"][o][col]["区分"] == "単独正解" for o in ORDERS))
    return out


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8")), json.load(open(sys.argv[2], encoding="utf-8"))), ensure_ascii=False, indent=1))
