"""I49zzzt 段 3: 行 → 章 → 本 の木で引く道具（`intervention/i49zzzt_tree.py`）。段 2 の lines.tsv（PC の中だけ）を読む。本文は出さない。

出す物（数と、問いの語だけ）:
  道案内   節の持ち方（行の鍵の和 / 2 つ組の波の和 / 数え）と次元ごとに、正解の行を持つ本・章が上から何番目に来るか。問いをずらした時（当てずっぽう）の数も。
  降りて引く   幅（本, 章）ごとに、行の当たり（段 2 と同じ数え方）と、1 問あたりの比べた数。幅を全部にすると、平らな検索と同じに成る。
  例   黄金比の歩みで選んだ問いの、語・帯・本と章の順位（選り好み無し）。

python tools/i49zzzt_tree_run.py --lines <lines.tsv> --out <result.json> [--queries 300] [--dims 1024 4096] [--beams 1,1 1,2 2,4 2,8]
python tools/i49zzzt_tree_run.py --lines <lines.tsv> --out <result.json> --blocks      章の代わりに、決まった数の行ごとの束を節にする（節に入れる数を次元の 4 分の 1 ほどまでに抑える）。節 = 数え・葉 = 波 の形も測る。
python tools/i49zzzt_tree_run.py --lines <lines.tsv> --out <result.json> --order       語の順が要る問いを機械的に作れるか、材料の数だけ数える。
python tools/i49zzzt_tree_run.py --lines <lines.tsv> --out <result.json> --order_run   その問いで、順を区別する結び方 (b)（`intervention/i49zzzt_order.py`）を比べる。
python tools/i49zzzt_tree_run.py --lines <lines.tsv> --out <result.json> --dims 1024 --shares 0.25 1 4   束 1 つに入れる数を変えて、波の節がどこまで持つかを見る。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzt_books as B  # noqa: E402
import i49zzzt_tree as T  # noqa: E402


def read_lines(path):
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.reader(f, delimiter="\t")
        next(r)
        return [(b, int(c), int(k), ln) for b, c, k, ln in r]


def golden(n, k):
    """0〜n-1 から、黄金比の歩みで k 個（重ならない様に。選り好みをしないための選び方）。"""
    out, i = [], 1
    while len(out) < min(k, n):
        j = int((i * B.PHI * n) % n)
        i += 1
        if j not in out:
            out.append(j)
    return out


def run(rows, n_queries=300, dims=(1024, 4096), beams=((1, 1), (1, 2), (2, 4), (2, 8)), n_examples=8, shift=7):
    qs = B.make_queries(rows, n_queries)
    trees = [T.Tree(rows, "数え")] + [T.Tree(rows, k, d) for d in dims for k in T.KINDS[:2]]
    label = lambda t: t.name if t.kind == "数え" else f"{t.name}・{t.dims} 次元"
    res = dict(行の合計=len(rows), 問いの数=len(qs), 本の数=len(trees[0].books), 章の数=len(trees[0].chaps),
               章の行の数=dict(一番少ない=int(np.bincount(trees[0].row_chap).min()), 一番多い=int(np.bincount(trees[0].row_chap).max())),
               正解の章の数の平均=round(sum(len({int(trees[0].row_chap[r]) for r in q["正解"]}) for q in qs) / max(len(qs), 1), 2),
               道案内=[], 降りて引く=[], 例=[])
    detail = {}
    for t in trees:
        for s in (0, shift):
            r = T.route(t, rows, qs, s)
            r["節"] = label(t)
            r["節の保存量"] = t.node_storage()
            res["道案内"].append(r)
        detail[label(t)] = T.route(t, rows, qs, 0, detail=True)
        flat = B.evaluate(t.leaf, rows, qs)
        res["降りて引く"].append(dict(節=label(t), 幅="平ら（全部の行）", 全体=flat["全体"], 帯ごと=flat["帯ごと"], 一問あたりの比べた数=len(rows)))
        for bb, bc in beams:
            e = B.evaluate(T.Descent(t, bb, bc), rows, qs)
            res["降りて引く"].append(dict(節=label(t), 幅=f"本 {bb}・章 {bc}", 全体=e["全体"], 帯ごと=e["帯ごと"], 一問あたりの比べた数=e["保存量"]["一問あたりの比べた数"]))
    for j in golden(len(qs), n_examples):
        q = qs[j]
        res["例"].append(dict(問いの番号=j, 問い=q["問い"], 帯=q["帯"], 正解の行の数=len(q["正解"]),
                             順位={k: dict(本=v[j]["book"], 章=v[j]["chap"]) for k, v in detail.items()}))
    return res


def run_shares(rows, n_queries=300, dims=1024, shares=(0.25, 1.0, 4.0), targets=(150, 300, 600), shift=7):
    """束 1 つに入れる数を、次元の share 倍（0.25 = 4 分の 1、1 = 次元と同じ、4 = 次元の 4 倍）に変えた時の、道案内と降りて引いた当たり。
    束の上にもう 1 段を作ると、上の節には下の束の何倍もの行が入る。その時に波の節がどこまで持つかを、束の大きさを変えて先に見る。"""
    qs = B.make_queries(rows, n_queries)
    flat = B.evaluate(B.FlatWaves(rows, dims), rows, qs)["全体"]
    res = dict(行の合計=len(rows), 問いの数=len(qs), 次元=dims, 平らな波=flat, 束=[])
    for sh in shares:
        blk = T.block_size(rows, dims, sh)
        br = T.block_rows(rows, blk)
        for kind in ("数え", "2 つ組の波の和"):
            t = T.Tree(br, kind, dims, wave_leaf=True) if kind == "数え" else T.Tree(br, kind, dims)
            det = T.route(t, br, qs, 0, detail=True)
            one = dict(節=t.name, 入れる割合=sh, 束の行の数=blk, 束の数=len(t.chaps), 節の保存量=t.node_storage(), 道案内=T.route(t, br, qs)["全体"], 道案内_ずらし=T.route(t, br, qs, shift)["全体"],
                       道案内_一行だけ=T.route(t, br, qs)["帯ごと"]["1 行だけ"], 降りて引く=[],
                       例=[dict(問いの番号=j, 問い=qs[j]["問い"], 帯=qs[j]["帯"], 束の順位=det[j]["chap"]) for j in golden(len(qs), 8)])
            for tg in targets:
                k = max(round(tg / blk), 1)
                e = B.evaluate(T.Descent(t, len(t.books), k), br, qs)
                one["降りて引く"].append(dict(残す束=k, 全体=e["全体"], 一行だけ=e["帯ごと"]["1 行だけ"], 一問あたりの比べた数=e["保存量"]["一問あたりの比べた数"]))
            res["束"].append(one)
    return res


def run_blocks(rows, n_queries=300, dims=(1024, 4096), targets=(150, 300, 600), shift=7):
    """章の代わりに、決まった数の行ごとの束を節にする（束の大きさは block_size）。本の段では絞らない。
    targets: 降りた先で比べる行の数の目安。残す束の数 = 目安 ÷ 束の行の数（1 以上）。問いは章の木と同じ物。"""
    qs = B.make_queries(rows, n_queries)
    res = dict(行の合計=len(rows), 問いの数=len(qs), 束=[], 節は数えで葉は波=[])
    for d in dims:
        blk = T.block_size(rows, d)
        br = T.block_rows(rows, blk)
        for kind in ("数え",) + T.KINDS[:2]:
            t = T.Tree(br, kind, d)
            one = dict(節=t.name, 次元=d, 束の行の数=blk, 束の数=len(t.chaps), 節の保存量=t.node_storage(), 道案内=T.route(t, br, qs)["全体"], 道案内_ずらし=T.route(t, br, qs, shift)["全体"],
                       道案内_一行だけ=T.route(t, br, qs)["帯ごと"]["1 行だけ"], 降りて引く=[])
            det = T.route(t, br, qs, 0, detail=True)
            one["例"] = [dict(問いの番号=j, 問い=qs[j]["問い"], 帯=qs[j]["帯"], 束の順位=det[j]["chap"]) for j in golden(len(qs), 8)]
            for tg in targets:
                k = max(round(tg / blk), 1)
                e = B.evaluate(T.Descent(t, len(t.books), k), br, qs)
                one["降りて引く"].append(dict(残す束=k, 全体=e["全体"], 一行だけ=e["帯ごと"]["1 行だけ"], 一問あたりの比べた数=e["保存量"]["一問あたりの比べた数"]))
            res["束"].append(one)
        m = T.Tree(rows, "数え", d, wave_leaf=True)
        one = dict(節=m.name, 次元=d, 章の数=len(m.chaps), 節の保存量=m.node_storage(), 平ら=B.evaluate(m.leaf, rows, qs)["全体"], 降りて引く=[])
        for bc in (2, 4, 8):
            e = B.evaluate(T.Descent(m, len(m.books), bc), rows, qs)
            one["降りて引く"].append(dict(残す章=bc, 全体=e["全体"], 一行だけ=e["帯ごと"]["1 行だけ"], 一問あたりの比べた数=e["保存量"]["一問あたりの比べた数"]))
        res["節は数えで葉は波"].append(one)
    return res


def run_order(rows, dims=(1024, 4096)):
    """語の順が要る問い（同じ 2 語が両方の順で出る行）で、行の持ち方 3 つを比べる。例は、黄金比の歩みで選んだ問いの語と、問いごとの勝ち負け。"""
    import i49zzzt_order as O
    res = {}
    for name, adj in (("隣り合った語の問い", True), ("同じ行の中の語の問い", False)):
        qs = O.order_queries(rows, adj)
        one = dict(問いの数=len(qs), 結果=[], 例=[])
        per = {}
        for d in dims:
            for kind in O.KINDS:
                ix = O.OrderIndex(rows, d, kind)
                one["結果"].append(O.order_eval(ix, qs))
                per[ix.name] = O.order_eval(ix, qs, detail=True)
        for j in golden(len(qs), 8):
            one["例"].append(dict(問い=list(qs[j]["問い"]), 正解の行=len(qs[j]["正解"]), 罠の行=len(qs[j]["罠"]), 正解が罠より上の割合={k: v[j] for k, v in per.items()}))
        res[name] = one
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--queries", type=int, default=300)
    ap.add_argument("--dims", type=int, nargs="+", default=[1024, 4096])
    ap.add_argument("--beams", nargs="+", default=["1,1", "1,2", "2,4", "2,8"])
    ap.add_argument("--blocks", action="store_true", help="章の代わりに、決まった数の行ごとの束を節にする試し")
    ap.add_argument("--order", action="store_true", help="語の順が要る問いの材料（同じ 2 語が両方の順で出る行）を数えるだけ")
    ap.add_argument("--order_run", action="store_true", help="語の順が要る問いで、順を区別する結び方 (b) を比べる")
    ap.add_argument("--shares", type=float, nargs="+", help="束 1 つに入れる数を、次元の何倍にするか（例: 0.25 1 4）。--dims の最初の値だけを使う")
    a = ap.parse_args()
    if a.shares:
        res = run_shares(read_lines(a.lines), a.queries, a.dims[0], tuple(a.shares))
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    if a.order_run:
        res = run_order(read_lines(a.lines), tuple(a.dims))
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    if a.order:
        res = B.order_summary(read_lines(a.lines))
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    if a.blocks:
        res = run_blocks(read_lines(a.lines), a.queries, tuple(a.dims))
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    res = run(read_lines(a.lines), a.queries, tuple(a.dims), tuple(tuple(int(x) for x in b.split(",")) for b in a.beams))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
