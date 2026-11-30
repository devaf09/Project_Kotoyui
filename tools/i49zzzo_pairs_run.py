"""I49zzzo: 履歴だけが違う対の表（v3）で、読み方を比べる。読み方は `intervention/i49zzzo_pairs.py` の頭に書いた。

python tools/i49zzzo_pairs_run.py --items <scene_items_v3.tsv> --aux <scene_items_v3_aux.tsv> --out <数.json> [--half 1]
出すのは数だけ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzo_pairs as O  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--aux", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--half", type=float, default=1.0)
    a = ap.parse_args()
    res = dict(表=os.path.basename(a.items), 半減期=a.half, **O.measure(S.read_items(a.items), S.read_aux(a.aux), a.half))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for part in ("採点用", "対照"):
        if part in res:
            for n, x in res[part]["読み方"].items():
                print(f"{part}\t{n}\t当たり {x['当たり']:.3f}\t同点 {x['同点']}\t両方当たり {x['両方当たり']}/{x['対の数']}\t{x['条件ごと']}", flush=True)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
