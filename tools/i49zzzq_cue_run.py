"""I49zzzq: 問い掛けがどの状態を指すかを、状態の言い方との近さで読む。読み方は `intervention/i49zzzq_cue.py` の頭に書いた。

python tools/i49zzzq_cue_run.py --items <表.tsv> --aux <補助表.tsv> --train <q12_state_train.tsv> --out <数.json> [--chain]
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
import i49zzzq_cue as Q  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--aux", required=True)
    ap.add_argument("--train", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--chain", action="store_true", help="つないだ形（状態の印を使わない）の数を出す")
    a = ap.parse_args()
    res = dict(表=os.path.basename(a.items), 学びの表=os.path.basename(a.train), **(Q.measure_chain if a.chain else Q.measure)(S.read_items(a.items), S.read_aux(a.aux), P.read_train(a.train)))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
