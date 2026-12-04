"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #232）: 束の長さをそろえた 16 行・2 束で、周りの行と提示順が親の選択に効くかを見る短い診断（154 節、合成診断）。

資料: 背景 X = F001〜F007、背景 Y = F294〜F300（302 行の資料の番号と順のまま）。各背景の最後に T または C を 1 行。8 行 × 2 束。
版 1 = [X+T][Y+C]、版 2 = [Y+C][X+T]、版 3 = [X+C][Y+T]、版 4 = [Y+T][X+C]。同じ 16 行の並び替えで、独立 4 問とは数えない。
問いは 148 節の問い 1、正解はどの版も T。木は I49zzzt の既存のまま（8 行束、親 = 数え / 行の鍵の和、葉 = S と同じ鍵）。残す束は 1 だけ。
親の点 = 分子 ÷ 分母（数え: Σ 問いの数 × 束の数 ÷ 束の数えの大きさ。行の鍵の和: Re⟨束の和, 問いの鍵⟩ ÷ 束の和の大きさ）。分子と分母を別々に残す。
親の同点は入力順（既存の作り）、葉の同点は保留。文は研究担当の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。
結果が変わっても変わらなくても、元の 302 行で束の短さが原因だったとは言えない。
"""
from __future__ import annotations

import json
from collections import Counter

import numpy as np

import i49zzzt_books as BK
import i49zzzt_tree as TR
import i49zzzzz_p0b9 as B9

BLOCK = 8
X_ROWS = tuple(range(0, 7))
Y_ROWS = tuple(range(293, 300))
VERSIONS = {"版1": (("X", "T"), ("Y", "C")), "版2": (("Y", "C"), ("X", "T")), "版3": (("X", "C"), ("Y", "T")), "版4": (("Y", "T"), ("X", "C"))}


def _parts(tree, query):
    """束ごとの (分子, 分母)。点は既存の node_scores の物を別に使う。"""
    if tree.kind == "数え":
        q = sum((BK.grams(w) for w in [query]), Counter())
        return [(float(sum(v * x.get(k, 0) for k, v in q.items())), float(n)) for x, n in zip(tree.c, tree.cn)]
    qk = tree.leaf.key([query])
    return [(float(a), float(n)) for a, n in zip(np.real(tree.c.conj() @ qk), tree.cn)]


def _one(rows, query):
    ids = [i for i, _ in rows]
    raw = TR.block_rows([("本", 0, k, x) for k, (_, x) in enumerate(rows)], BLOCK)
    q = [query]
    out = {}
    for kind in B9.PARENTS:
        tree = TR.Tree(raw, kind, 1024, wave_leaf=True) if kind == "数え" else TR.Tree(raw, kind, 1024)
        leaf = tree.leaf.scores(q)
        _, sc = tree.node_scores(q)
        parts = _parts(tree, query)
        tb, cb = (int(tree.row_chap[ids.index(r)]) for r in "TC")
        keep = int(np.argsort(-sc, kind="stable")[0])
        inb = tree.row_chap == keep
        pick, n = B9._top([i for i, m in zip(ids, inb) if m], [float(v) for v, m in zip(leaf, inb) if m])
        flat, flat_n = B9._top(ids, leaf)
        out[kind] = dict(束の行の数=[int(np.sum(tree.row_chap == c)) for c in range(len(tree.chaps))], Tの束=tb, Cの束=cb,
                         分子=dict(T=parts[tb][0], C=parts[cb][0]), 分母=dict(T=parts[tb][1], C=parts[cb][1]), 点=dict(T=float(sc[tb]), C=float(sc[cb])),
                         点差_T引くC=float(sc[tb]) - float(sc[cb]), 首位同点の数=int(np.sum(sc == sc.max())), 残した束=keep, 残した束の中身="T の束" if keep == tb else "C の束",
                         葉で選んだ行=pick, 葉の首位の数=n, 正解の行を選んだ=pick == "T",
                         平ら=dict(Tの点=float(leaf[ids.index("T")]), Cの点=float(leaf[ids.index("C")]), 選んだ行=flat, 首位の数=flat_n))
    return out


def books(data):
    f = data["F"]
    bg = dict(X=[(f"F{i + 1:03d}", f[i]) for i in X_ROWS], Y=[(f"F{i + 1:03d}", f[i]) for i in Y_ROWS])
    return {name: [r for b, last in v for r in bg[b] + [(last, data[last])]] for name, v in VERSIONS.items()}


def measure(data):
    q = data["問い"]["問い1"]
    return dict(行の数=16, 束の行の数=BLOCK, 残す束の数=1, 版={name: dict(並び=[i for i, _ in rows], **_one(rows, q)) for name, rows in books(data).items()})


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
