"""I49zzzi: 内面の波から、先の文の向きを読めるか。青空文庫の長い作品で数える（持ち主の案、追記 20。未確定の試し）。

作品と文の向きは I49b と同じ作り（`tools/i49b_read_long.py` の pick_works と Vecs）。作品ごとに器を新しくして測る。
読み方と測る物は `intervention/i49zzzi_ahead.py` の頭に書いた。切れ目は、見出しか改ページの直後の文。本文は扱わない（出すのは数だけ）。

python tools/i49zzzi_ahead_run.py --src <元の本文の置き場> --conllu <青空文庫の conllu> --content <content_boards.json> \
    --func <func_boards.json> --wave <波の板（.npz と .json の名前）> --out <数.json> [--input B] [--works 5] [--shuffle]

--export <置き場>: 文の向きの並び（数だけ、本文は入らない）を作品ごとに置く。`tools/i49zzzi_outside_run.py` が読む。
--shuffle: 決まりの無い世界（文の順を並べ替える）。どの読み方も見分けが .5 に落ちる事を確かめるための物。
最後の 1 行に、数の全部を JSON で出す。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import i49zzzi_ahead as A  # noqa: E402


def mean_of(rs):
    """作品ごとの数を、作品の平均にする（数だけ）。"""
    out = {}
    for h in rs[0]["先"]:
        out[h] = {k: {m: round(float(np.mean([r["先"][h][k][m] for r in rs])), 4) for m in ("近さ", "見分け", "一位")} for k in A.NAMES}
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("src", "conllu", "content", "func", "wave", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--input", default="B", choices=("A", "B"))
    ap.add_argument("--works", type=int, default=5)
    ap.add_argument("--points", type=int, default=1000)
    ap.add_argument("--shuffle", action="store_true")
    ap.add_argument("--export", default=None, help="文の向きの並び（数だけ）を作品ごとに .npy で置く場所。外の仕組みの試し用")
    a = ap.parse_args()
    import i49b_read_long as RL
    t0 = time.time()
    works = RL.pick_works(a.src, a.conllu, n=a.works)
    print("作品", [len(w) for w in works], f"{time.time() - t0:.0f} 秒", flush=True)
    import spacy
    nlp = spacy.load("ja_ginza")
    vec = RL.Vecs(a)
    make = vec.A if a.input == "A" else vec.B
    rs = []
    for i, w in enumerate(works):
        t1 = time.time()
        got = [(make(d), bool(m["見出し"] or m["改ページ"])) for d, (_, m) in zip(nlp.pipe([s for s, _ in w], batch_size=256), w)]
        keep = [(x, m) for x, m in got if x is not None]
        X = np.stack([x for x, _ in keep]).astype(np.complex64)
        marks = np.asarray([m for _, m in keep])
        if a.export:
            os.makedirs(a.export, exist_ok=True)
            np.save(os.path.join(a.export, f"work{i}.npy"), X)
        if a.shuffle:
            X, marks = A.shuffled(X), None
        r = A.measure(X, marks=marks, points=a.points, say=lambda s: print(" ", s, flush=True))
        r["向きの無い文"] = len(got) - len(keep)
        rs.append(r)
        print("作品", i, "文", len(keep), f"{time.time() - t1:.0f} 秒", json.dumps(r["先"]["1"], ensure_ascii=False), flush=True)
    res = dict(入力=a.input, 並べ替え=bool(a.shuffle), 作品の数=len(rs), 平均=mean_of(rs), 作品ごと=rs, 秒=round(time.time() - t0))
    if rs and "切れ目" in rs[0]:
        res["切れ目の平均"] = {k: round(float(np.mean([r["切れ目"]["見分け"][k] for r in rs if r["切れ目"]["見分け"][k] is not None])), 4) for k in A.NAMES}
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("済み", res["秒"], "秒", flush=True)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
