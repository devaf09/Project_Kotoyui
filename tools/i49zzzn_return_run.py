"""I49zzzn 段 2: 人が話した話し合いで、戻った話題を、場面を単位にして見分ける。読み方は `intervention/i49zzzn_return.py` の頭に書いた。

python tools/i49zzzn_return_run.py --dir <対話の csv が並ぶフォルダ> --out <数.json> [--tag_col 3] [--text_col 6] [--picks 6] [--kind] [--cues [--speaker_col N]]
csv の読み方は run96（tools/i49zzzn_real_detour_run.py）と同じ。材料はリポジトリに入れない。出すのは数と、対話の番号・場面の番号だけ（発話の文も、話題の印も出さない）。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzn_return as R  # noqa: E402
from i49zzzn_real_detour_run import read_dialogue  # noqa: E402
from i49zzzt_tree_run import golden  # noqa: E402


def run(dialogues, picks=6):
    qs = R.prepare(dialogues)
    out, recs = R.measure(qs, detail=True)
    out["例"] = [dict(対話=qs[i]["d"], 場面=qs[i]["k"], 候補の数=qs[i]["n"], 正解の場面の数=len(qs[i]["good"]), 正解が_2_つ前に有る=qs[i]["k"] - 2 in qs[i]["good"],
                    正解の順位={name: ranks[i] for name, _, ranks in recs}) for i in golden(len(qs), picks)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag_col", type=int, default=3)
    ap.add_argument("--text_col", type=int, default=6)
    ap.add_argument("--picks", type=int, default=6)
    ap.add_argument("--cues", action="store_true", help="段 4（run134）: 切れ目・新しい話題を、新しさの量・発話の頭と終わりの文字・話し手の交代で分けられる割合")
    ap.add_argument("--speaker_col", type=int, help="話し手の列（0 から数える）。--cues と一緒に使う")
    ap.add_argument("--kind", action="store_true", help="段 3（run133）: 戻りか新しい話題か、場面の切れ目か途中か、を分けられる割合だけを出す")
    a = ap.parse_args()
    files = sorted(glob.glob(os.path.join(a.dir, "*.csv")))
    D = [read_dialogue(f, a.tag_col, a.text_col) for f in files]
    if a.cues:
        res = dict(対話のファイル=len(files), 新しさの量=R.cue_novelty(D), 頭と終わりの文字=R.cue_edges(D))
        if a.speaker_col is not None:
            import csv
            SP2 = []                                                    # 印が空の行は read_dialogue が落とすので、同じ決まりで読む
            for f in files:
                with open(f, encoding="utf-8", newline="") as h:
                    rows = list(csv.reader(h))[1:]
                SP2.append([r[a.speaker_col].strip() for r in rows if len(r) > max(a.tag_col, a.text_col) and r[a.tag_col].strip()])
            assert all(len(x) == len(y) for x, y in zip(SP2, D)), "話し手の列と発話の数が合わない"
            res["話し手の交代"] = R.cue_speaker(D, SP2)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    res = dict(対話のファイル=len(files), 戻りか新しいか=R.start_kind(D), 切れ目=R.boundary(D)) if a.kind else dict(対話のファイル=len(files), **run(D, a.picks))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
