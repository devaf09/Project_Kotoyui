"""I49zzzt: 取り外せる資料の記録の、部品だけを作り物で確かめる道具（`intervention/i49zzzt_shelf.py`。段 1）。

  1. 左右を入れ替えた組が別の波になるか（左の席の位相 / 決まった並べ替え）と、1 語から相手を引けるか。
  2. 節の波 1 本に足して良い数（入っている語と入っていない語を分けられる割合。足した数 × 次元）。
  3. 一冊を外す（外した本の語が消えるか、残りの本の語が残るか、足して外すを繰り返した後の誤差）。
手で置いた物: DIMS、COUNTS、本の数、一冊の語の数、繰り返しの数。

python tools/i49zzzt_shelf_run.py --out out.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzt_shelf as T  # noqa: E402

DIMS = (256, 1024, 4096)
COUNTS = (16, 64, 256, 1024, 4096, 16384)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = dict(左右の区別=[T.order_check(d) for d in DIMS], 節に足して良い数=[T.present_score(n, d) for d in DIMS for n in COUNTS], 一冊を外す=[T.shelf_check(d) for d in DIMS])
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
