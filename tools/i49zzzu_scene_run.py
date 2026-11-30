"""I49zzzu: 状況波（場面の波）を一緒に入れる案を、作り物で確かめる道具（`intervention/i49zzzu_scene.py`）。本物の文は使わない。

入れる出来事の数を、次元の 1/16 倍から 4 倍まで変えて、持ち方（元だけ / ただ足す / 結ぶ / 分ける）ごとに、場面を当てる割合と、出来事を見分ける割合を数える。
python tools/i49zzzu_scene_run.py [--out docs/numbers/i49zzzu.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzu_scene as U  # noqa: E402

RATIOS = (1 / 16, 1 / 8, 1 / 4, 1 / 2, 1, 2, 4)


def run(settings=((1024, 8, RATIOS), (1024, 32, RATIOS), (4096, 8, RATIOS[:5]))):
    out = []
    for dims, scenes, ratios in settings:
        for r in ratios:
            out.extend(U.compare(int(dims * r), scenes, dims))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "..", "docs", "numbers", "i49zzzu.json"))
    a = ap.parse_args()
    res = dict(場面の波=run())
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in res["場面の波"]:
        print(r)


if __name__ == "__main__":
    main()
