"""I49zzzt 段 3: 行 → 章 → 本 の木で引く道具（`intervention/i49zzzt_tree.py`）。段 2 の lines.tsv（PC の中だけ）を読む。本文は出さない。

出す物（数と、問いの語だけ）:
  道案内   節の持ち方（行の鍵の和 / 2 つ組の波の和 / 数え）と次元ごとに、正解の行を持つ本・章が上から何番目に来るか。問いをずらした時（当てずっぽう）の数も。
  降りて引く   幅（本, 章）ごとに、行の当たり（段 2 と同じ数え方）と、1 問あたりの比べた数。幅を全部にすると、平らな検索と同じに成る。
  例   黄金比の歩みで選んだ問いの、語・帯・本と章の順位（選り好み無し）。

python tools/i49zzzt_tree_run.py --lines <lines.tsv> --out <result.json> [--queries 300] [--dims 1024 4096] [--beams 1,1 1,2 2,4 2,8]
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
    seen = []
    i = 1
    while len(seen) < min(n_examples, len(qs)):
        j = int((i * B.PHI * len(qs)) % len(qs))
        i += 1
        if j not in seen:
            seen.append(j)
    for j in seen:
        q = qs[j]
        res["例"].append(dict(問いの番号=j, 問い=q["問い"], 帯=q["帯"], 正解の行の数=len(q["正解"]),
                             順位={k: dict(本=v[j]["book"], 章=v[j]["chap"]) for k, v in detail.items()}))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--queries", type=int, default=300)
    ap.add_argument("--dims", type=int, nargs="+", default=[1024, 4096])
    ap.add_argument("--beams", nargs="+", default=["1,1", "1,2", "2,4", "2,8"])
    a = ap.parse_args()
    res = run(read_lines(a.lines), a.queries, tuple(a.dims), tuple(tuple(int(x) for x in b.split(",")) for b in a.beams))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
