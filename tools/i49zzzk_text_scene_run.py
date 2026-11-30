"""I49zzzk: 場面の 2 択を、文だけ（文字の並びの重なり）で選ぶ比べ役を数える。読み方は `intervention/i49zzzk_text_scene.py` の頭に書いた。

python tools/i49zzzk_text_scene_run.py --items <表.tsv> --out <数.json> [--halves 0.5,1,2,4,inf]
出すのは数だけ（文は出さない）。確かめの世界（候補の文を他の問いと入れ替えた表）の数も一緒に出す。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzk_text_scene as K  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--halves", default="1")
    a = ap.parse_args()
    qs = S.read_items(a.items)
    empty = sum(1 for q in qs for ln in q["履歴"] + list(q["候補"].values()) if not ln["文"])
    res = dict(表=os.path.basename(a.items), 文が空の行=empty, 半減期ごと={}, 確かめの世界={})
    for h in a.halves.split(","):
        res["半減期ごと"][h] = K.measure(qs, half=float(h))
        res["確かめの世界"][h] = K.measure(K.swapped(qs), half=float(h))
        print("半減期", h, {n: res["半減期ごと"][h]["読み方"][n]["当たり"] for n in K.NAMES}, flush=True)
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
