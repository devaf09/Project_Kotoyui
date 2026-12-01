"""I49zzzw: 人が話した話し合いで、「先を予測する」を、片寄りの無い二択の対で数える。読み方は `intervention/i49zzzw_next.py` の頭に書いた。

python tools/i49zzzw_next_run.py --dir <対話の csv が並ぶフォルダ> --speaker_col 0 --out <数.json> [--tag_col 3] [--text_col 6] [--picks 6]
csv の読み方は run96（tools/i49zzzn_real_detour_run.py）と同じ。材料はリポジトリに入れない。出すのは数と、対話の番号・発話の位置だけ（発話の文も、話題の印も、話し手の名前も出さない）。
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzw_next as N  # noqa: E402
from i49zzzn_real_detour_run import read_dialogue  # noqa: E402
from i49zzzt_tree_run import golden  # noqa: E402


def read_speakers(path, speaker_col, tag_col, text_col):
    """話し手の並び（印が空の行は read_dialogue が落とすので、同じ決まりで読む）。"""
    with open(path, encoding="utf-8", newline="") as h:
        rows = list(csv.reader(h))[1:]
    return [r[speaker_col].strip() for r in rows if len(r) > max(tag_col, text_col) and r[tag_col].strip()]


def run(D, SP, picks=6):
    res, det = N.measure(D, SP, detail=True)
    w, b, d = N.GRID[0]
    first = [x for x in det if (x["W"], x["B"], x["D"]) == (w, b, d) and x["読み方"] == N.READS[1]]
    ex = []
    for k in N.KINDS:
        rows = [x for x in first if x["種類"] == k]
        ex += [dict(種類=k, 対話=rows[i]["対話"], 早い側の時点=rows[i]["t1"], 遅い側の時点=rows[i]["t2"], 早い側の問い=rows[i]["問い1"], 遅い側の問い=rows[i]["問い2"]) for i in golden(len(rows), min(picks, len(rows)))]
    return dict(対話の数=len(D), 発話の数=sum(len(x) for x in D), 話し手の種類=sorted({len(set(s)) for s in SP}), 条件=res, 例=ex, 例の条件=dict(履歴の幅=w, 候補の幅=b, 先読みの距離=d, 読み方=N.READS[1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--speaker_col", type=int, required=True)
    ap.add_argument("--tag_col", type=int, default=3)
    ap.add_argument("--text_col", type=int, default=6)
    ap.add_argument("--picks", type=int, default=6)
    a = ap.parse_args()
    files = sorted(glob.glob(os.path.join(a.dir, "*.csv")))
    D = [read_dialogue(f, a.tag_col, a.text_col) for f in files]
    SP = [read_speakers(f, a.speaker_col, a.tag_col, a.text_col) for f in files]
    assert all(len(x) == len(y) for x, y in zip(SP, D)), "話し手の列と発話の数が合わない"
    res = dict(対話のファイル=len(files), **run(D, SP, a.picks))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
