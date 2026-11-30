"""I49zzzp: 文から状態を読んで、状態の表に入れる。読み方は `intervention/i49zzzp_state_text.py` の頭に書いた。

python tools/i49zzzp_state_text_run.py --items <scene_items_v3.tsv> --aux <scene_items_v3_aux.tsv> --out <数.json>
出すのは数だけ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzp_state_text as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--aux", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = dict(表=os.path.basename(a.items), **P.measure(S.read_items(a.items), S.read_aux(a.aux)))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
