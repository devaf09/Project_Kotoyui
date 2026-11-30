"""I49zzzn: 人が話した話し合い（話題の印付き）で、寄り道から戻る所の続きを文だけで選ぶ。読み方は `intervention/i49zzzn_real_detour.py` の頭に書いた。

python tools/i49zzzn_real_detour_run.py --dir <対話の csv が並ぶフォルダ> --out <数.json> [--tag_col 3] [--text_col 6] [--min_len 8]
csv は 1 行目が列の名前、1 行 = 1 発話。話題の印は tag_col 列目（0 から数える）、発話の文は text_col 列目。
材料はリポジトリに入れない。出すのは数だけ（発話の文も、話題の印の並びも出さない）。確かめの世界の数も一緒に出す。
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzn_real_detour as N  # noqa: E402


def read_dialogue(path, tag_col, text_col):
    out = []
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    for r in rows[1:]:
        if len(r) > max(tag_col, text_col) and r[tag_col].strip():
            out.append((r[tag_col].strip(), r[text_col]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag_col", type=int, default=3)
    ap.add_argument("--text_col", type=int, default=6)
    ap.add_argument("--min_len", type=int, default=N.MIN_LEN)
    a = ap.parse_args()
    t0 = time.time()
    files = sorted(glob.glob(os.path.join(a.dir, "*.csv")))
    D = [read_dialogue(f, a.tag_col, a.text_col) for f in files]
    res = dict(対話のファイル=len(files), 本番=N.measure(D, a.min_len), 確かめの世界=N.measure(D, a.min_len, swap=True))
    res["秒"] = round(time.time() - t0)
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
