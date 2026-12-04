"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #229、固定点 = #230）: 既存の木で、親を選んでから子を読み直すと、正解の行はどこで残りどこで落ちるか（153 節、作り物）。

資料と問いは 152 節の 4 条件（302 行）。木は I49zzzt の既存のまま（`i49zzzt_tree.py`）: 1 冊として、先頭から 8 行ごとの束（末尾は 6 行、38 束）。
親 = 「数え」（葉は波）と「行の鍵の和」。葉 = どちらも行ごとの鍵（平らな波。148 節の (ア) S と同じ鍵）。対照 = 全 302 行を同じ葉で探した結果。
既存の作り（結果を見る前に確かめた事）:
  親の点 = 数えは Σ 問いの数 × 束の数 ÷ 束の数えの大きさ、行の鍵の和は Re⟨束の和, 問いの鍵⟩ ÷ 束の和の大きさ。
  残す束 = 点の高い順に k 個（np.argsort の stable。同点は入力順 = 先頭の束が先）。k は既存の走りで使った 1・2・4・8。
  葉 = 残した束の行だけを葉の点で比べる。本は 1 冊なので本の段は素通り。
この部品が足す決まり: 最後の行は、残した行の中で点が単独で最大の行。完全に等しければ同点保留（148 節と同じ）。
別の診断: 正解の束を手で渡して、その束の行だけを葉で比べる。
文は研究担当の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。本体には組み込まない。
束の長さや周りの行が変わる影響を含むので、結果が変わっても「先に貸した」を読んだ事には成らない。葉の比べた数の減りは、原文の圧縮率ではない。
"""
from __future__ import annotations

import json

import numpy as np

import i49zzzt_tree as TR
import i49zzzzz_p0b4 as B4

BLOCK = 8
BEAMS = (1, 2, 4, 8)
PARENTS = ("数え", "行の鍵の和")


def _top(ids, scores):
    top = max(scores)
    hit = [i for i, v in zip(ids, scores) if v == top]
    return (hit[0] if len(hit) == 1 else None), len(hit)


def _one(rows, query, right):
    ids = [i for i, _ in rows]
    raw = TR.block_rows([("本", 0, k, x) for k, (_, x) in enumerate(rows)], BLOCK)
    q = [query]
    out = {}
    for kind in PARENTS:
        tree = TR.Tree(raw, kind, 1024, wave_leaf=True) if kind == "数え" else TR.Tree(raw, kind, 1024)
        leaf = tree.leaf.scores(q)
        _, sc = tree.node_scores(q)
        tb = int(tree.row_chap[ids.index(right)])
        flat, flat_n = _top(ids, leaf)
        res = dict(束の数=len(tree.chaps), 正解の束=tb, 正解の束の行の数=int(np.sum(tree.row_chap == tb)), 親での正解の束の順位=1 + int(np.sum(sc > sc[tb])),
                   親で正解の束と同じ点の束=int(np.sum(sc == sc[tb])) - 1, 親の首位同点の数=int(np.sum(sc == sc.max())), 親の点_正解の束=float(sc[tb]), 親の点_最大=float(sc.max()),
                   平らな検索=dict(選んだ行=flat, 首位の数=flat_n, 正解の行の順位=1 + int(np.sum(leaf > leaf[ids.index(right)]))), 残す束ごと={})
        order = np.argsort(-sc, kind="stable")
        for k in BEAMS:
            d = TR.Descent(tree, 1, k).scores(q)
            mask = d > -2.0
            kept = [i for i, m in zip(ids, mask) if m]
            pick, n = _top(kept, [float(v) for v, m in zip(d, mask) if m])
            edge = float(sc[order[k - 1]])
            res["残す束ごと"][str(k)] = dict(残した束=[int(c) for c in order[:k]], 正解の束が残った=bool(mask[ids.index(right)]), 比べた葉の数=int(mask.sum()),
                                        境目と同じ点の束=int(np.sum(sc == edge)), 境目の同点を入力順で決めた=bool(np.sum(sc == edge) > np.sum(sc[order[:k]] == edge)),
                                        選んだ行=pick, 首位の数=n, 正解の行の順位=(1 + int(np.sum(d[mask] > d[ids.index(right)])) if mask[ids.index(right)] else "探索外"),
                                        正解の行を選んだ=pick == right, 平らな検索と同じ行=pick == flat)
        inb = tree.row_chap == tb
        pick, n = _top([i for i, m in zip(ids, inb) if m], [float(v) for v, m in zip(leaf, inb) if m])
        res["診断_正解の束を手で渡す"] = dict(比べた葉の数=int(inb.sum()), 選んだ行=pick, 首位の数=n, 正解の行を選んだ=pick == right)
        res["保存量"] = dict(束の表=dict(行から束=len(ids), 束から本=len(tree.chaps)), 親=tree.node_storage(), 全部の葉=tree.leaf.storage())
        out[kind] = res
    s = B4.scores(B4.COLS[0], rows, query, None)
    out["葉と 148 節の S の点の最大絶対差"] = float(max(abs(float(a) - s[i]) for a, i in zip(leaf, ids)))
    return out


def measure(data, extra):
    f = [(f"F{i + 1:03d}", x) for i, x in enumerate(data["F"])]
    books = {"遠・競合有・問い1": (B4.book(data, B4.DIST[1], B4.RIVAL[1]), data["問い"]["問い1"], "T"),
             "遠・競合有・問い3": (B4.book(data, B4.DIST[1], B4.RIVAL[1]), extra["問い3"], "T"),
             "U→F→V・問い1": ([("U", extra["U"])] + f + [("V", extra["V"])], data["問い"]["問い1"], "U"),
             "V→F→U・問い1": ([("V", extra["V"])] + f + [("U", extra["U"])], data["問い"]["問い1"], "V")}
    return dict(候補の行=302, 束の行の数=BLOCK, 残す束の数=list(BEAMS), 条件={name: dict(正解の行=right, **_one(rows, q, right)) for name, (rows, q, right) in books.items()})


if __name__ == "__main__":
    import sys
    a = [json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3]]
    print(json.dumps(measure(*a), ensure_ascii=False, indent=1))
