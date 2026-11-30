"""I49zzzj: 場面を保つ表現の比べを、表（人物・場所・物・目標のラベル付きの 2 択の問い）で数える。

表の形と読み方は `intervention/i49zzzj_scene.py` の頭に書いた。出すのは数だけ。

python tools/i49zzzj_scene_run.py --items <表.tsv> --out <数.json> [--half 4] [--probe 3]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--half", type=float, default=S.HALF)
    ap.add_argument("--probe", type=int, default=3, help="切れ目を見る検査の行")
    a = ap.parse_args()
    qs = S.read_items(a.items)
    r = S.measure(qs, half=a.half, probe=a.probe)
    json.dump(r, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for n in S.NAMES:
        x = r["読み方"][n]
        print(f"{n}\t当たり {x['当たり']:.3f}\t同点 {x['同点']}\t切れ目（全部の行） {x['切れ目の見分け']}\t切れ目（検査の行） {x['検査の行の見分け']}", flush=True)
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
