"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #239）: 自然な短い場面で、答えに必要な 2 行が束の境目をまたぐ時と同じ束に入る時に、根拠の行を全部拾えるか（155 節）。

資料: 研究担当が書いた 16 行の場面（1 行 = 1 候補）。問いはこちらで測る前に作って固定した 2 つ（2 行をたどる問い、1 行で決まる対照）。
版: またぐ版 = 01〜16 の順。同じ束の版 = 01 だけ末尾へ移す。どちらも 8 行 × 2 束で、行 ID は変えない。同じ場面の対照で、独立 2 場面とは数えない。
方法は既存のまま: 平らな葉 S（行ごとの鍵）、親 = 数え / 行の鍵の和、残す束 1・2、葉 = S と同じ鍵。親の同点は入力順。
記録: 残った束、根拠の行が全部残ったか、探索外に成った根拠の行、葉の上位何行まで読めば根拠が全部そろうか（同点は同じ順位の範囲 = 悪い側の端で数える）。
検索器に渡すのは行の文と問いの文だけ。行 ID・答え・根拠・版の名は採点だけが使う。人物を自動で答える入口は無いので、答えを出せたかは未評価。
文は研究担当の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。本体には組み込まない。
"""
from __future__ import annotations

import json

import numpy as np

import i49zzzt_tree as TR
import i49zzzzz_p0b9 as B9

BLOCK = 8
BEAMS = (1, 2)


def versions(ids):
    """またぐ版 = そのまま。同じ束の版 = 先頭の行だけ末尾へ。"""
    return {"またぐ版": list(ids), "同じ束の版": list(ids[1:]) + [ids[0]]}


def _need(ids, scores, mask, proof):
    """残った行の中で、根拠が全部そろうまでに読む行の数。同点は悪い側（同じ点の行を全部読む）。順位の範囲も返す。"""
    kept = [(i, float(v)) for i, v, m in zip(ids, scores, mask) if m]
    rng = {}
    for p in proof:
        hit = [v for i, v in kept if i == p]
        if not hit:
            rng[p] = "探索外"
            continue
        rng[p] = [1 + sum(v > hit[0] for _, v in kept), sum(v >= hit[0] for _, v in kept)]
    done = all(v != "探索外" for v in rng.values())
    return dict(根拠の順位の範囲=rng, 根拠が全部残った=done, 探索外の根拠=[p for p, v in rng.items() if v == "探索外"],
                そろうまでに読む行=(max(v[1] for v in rng.values()) if done else "そろわない"))


def _one(rows, query, proof):
    ids = [i for i, _ in rows]
    raw = TR.block_rows([("本", 0, k, x) for k, (_, x) in enumerate(rows)], BLOCK)
    q = [query]
    out = {}
    for kind in B9.PARENTS:
        tree = TR.Tree(raw, kind, 1024, wave_leaf=True) if kind == "数え" else TR.Tree(raw, kind, 1024)
        leaf = tree.leaf.scores(q)
        _, sc = tree.node_scores(q)
        order = np.argsort(-sc, kind="stable")
        top, n = B9._top(ids, leaf)
        res = dict(束の中身=[[i for i, c in zip(ids, tree.row_chap) if c == b] for b in range(len(tree.chaps))], 根拠の束={p: int(tree.row_chap[ids.index(p)]) for p in proof},
                   親の点=[float(v) for v in sc], 親の首位同点の数=int(np.sum(sc == sc.max())),
                   平ら=dict(首位の行=top, 首位の数=n, 読んだ行=len(ids), **_need(ids, leaf, [True] * len(ids), proof)), 残す束ごと={})
        for k in BEAMS:
            d = TR.Descent(tree, 1, k).scores(q)
            mask = d > -2.0
            kept = [i for i, m in zip(ids, mask) if m]
            top, n = B9._top(kept, [float(v) for v, m in zip(d, mask) if m])
            res["残す束ごと"][str(k)] = dict(残した束=[int(c) for c in order[:k]], 比べた葉の数=int(mask.sum()), 首位の行=top, 首位の数=n, **_need(ids, d, mask, proof))
        out[kind] = res
    return out


def measure(scene):
    ids = sorted(scene["行"])
    out = {}
    for qn, qv in scene["問い"].items():
        out[qn] = dict(根拠=qv["根拠"], 答えを出せたか="未評価（人物を自動で答える入口が無い）",
                       版={vn: dict(並び=order, **_one([(i, scene["行"][i]) for i in order], qv["文"], qv["根拠"])) for vn, order in versions(ids).items()})
    return dict(行の数=len(ids), 束の行の数=BLOCK, 残す束の数=list(BEAMS), 問い=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
