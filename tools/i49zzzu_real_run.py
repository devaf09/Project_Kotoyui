"""I49zzzu 段 2: 状況波を本物の行で見る道具（`intervention/i49zzzu_real.py`）。場面 = 章。本文は出さない（数だけ）。

python tools/i49zzzu_real_run.py --lines <lines.tsv> --out <result.json> [--contexts 3 8 20] [--dims 1024] [--queries 300] [--picks 200]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzt_books as B  # noqa: E402
import i49zzzu_real as R  # noqa: E402
from i49zzzt_tree_run import read_lines  # noqa: E402


def run(rows, contexts=(3, 8, 20), dims=1024, n_queries=300, picks=200):
    qs = B.make_queries(rows, n_queries)
    return dict(行の合計=len(rows), 問いの数=len(qs), 鍵どうしの近さ=[R.context_sim(rows, c, dims, picks) for c in contexts],
                章を当てる=[R.chapter_guess(rows, c, dims, picks) for c in contexts], 結んで引く=[R.bound_search(rows, qs, c, dims) for c in contexts])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--contexts", type=int, nargs="+", default=[3, 8, 20])
    ap.add_argument("--dims", type=int, default=1024)
    ap.add_argument("--queries", type=int, default=300)
    ap.add_argument("--picks", type=int, default=200)
    a = ap.parse_args()
    res = run(read_lines(a.lines), tuple(a.contexts), a.dims, a.queries, a.picks)
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
