"""I49zzzi の続き: 外の予想の仕組み（Chronos-2）を、同じ問いに当てる（持ち主の案、追記 20。未確定の試し）。

文の向きの並びは `tools/i49zzzi_ahead_run.py --export` が置いた .npy（数だけ）を読む。本文も解析の道具も要らない。
外の仕組みは手元で動かす（重みを落とすだけ。材料は外へ送らない）。CPU だけで動かす。
測る物は `intervention/i49zzzi_ahead.py` の measure_outside の頭に書いた。

python tools/i49zzzi_outside_run.py --x <.npy の置き場> --out <数.json> [--points 200] [--context 512] [--r 16] [--shuffle] [--threads 16]
--repeat_last: 外の仕組みの代わりに「最後の値を置く」を使う（道具の確かめ用。chronos が無くても動く）。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzi_ahead as A  # noqa: E402


def chronos_forecaster(model, threads, batch):
    import torch
    from chronos import Chronos2Pipeline
    torch.set_num_threads(int(threads))
    pipe = Chronos2Pipeline.from_pretrained(model, device_map="cpu")

    def forecast(ctxs, H, joint):
        out = []
        for i in range(0, len(ctxs), batch):
            part = ctxs[i: i + batch]
            if joint:                                       # 2 次元（本数 × 長さ）= 1 つの組として一緒に読む
                _, mean = pipe.predict_quantiles([torch.tensor(c) for c in part], prediction_length=H, quantile_levels=[0.5])
                out += [np.asarray(m, dtype=np.float32) for m in mean]
            else:                                           # 1 次元の並び = 1 本ずつ読む
                flat = [torch.tensor(row) for c in part for row in c]
                _, mean = pipe.predict_quantiles(flat, prediction_length=H, quantile_levels=[0.5])
                m = np.stack([np.asarray(x, dtype=np.float32).reshape(-1) for x in mean])
                n = part[0].shape[0]
                out += [m[j * n: (j + 1) * n] for j in range(len(part))]
        return out
    return forecast


def mean_of(rs):
    out = dict(先={}, 内面の先の誤差の比={})
    for h in rs[0]["先"]:
        out["先"][h] = {k: {m: round(float(np.mean([r["先"][h][k][m] for r in rs])), 4) for m in ("近さ", "見分け", "一位")} for k in A.OUT_NAMES}
        out["内面の先の誤差の比"][h] = {k: round(float(np.mean([r["内面の先の誤差の比"][h][k] for r in rs])), 4) for k in A.IN_NAMES}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--x", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="amazon/chronos-2")
    ap.add_argument("--points", type=int, default=200)
    ap.add_argument("--context", type=int, default=512)
    ap.add_argument("--r", type=int, default=16)
    ap.add_argument("--threads", type=int, default=16)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--shuffle", action="store_true")
    ap.add_argument("--repeat_last", action="store_true", help="外の仕組みの代わりに「最後の値を置く」を使う（道具の確かめ用）")
    a = ap.parse_args()
    t0 = time.time()
    files = sorted(glob.glob(os.path.join(a.x, "work*.npy")))
    f = A.repeat_last if a.repeat_last else chronos_forecaster(a.model, a.threads, a.batch)
    print("読み込み", len(files), "作品", f"{time.time() - t0:.0f} 秒", flush=True)
    rs = []
    for i, p in enumerate(files):
        t1 = time.time()
        X = np.load(p)
        if a.shuffle:
            X = A.shuffled(X)
        r = A.measure_outside(X, f, r=a.r, points=a.points, context=a.context, say=lambda s: print(" ", s, f"{time.time() - t1:.0f} 秒", flush=True))
        rs.append(r)
        print("作品", i, "文", len(X), f"{time.time() - t1:.0f} 秒", json.dumps(r["先"]["1"], ensure_ascii=False), flush=True)
    res = dict(仕組み="最後の値を置く" if a.repeat_last else a.model, 並べ替え=bool(a.shuffle), 作品の数=len(rs), 平均=mean_of(rs), 作品ごと=rs, 秒=round(time.time() - t0))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("済み", res["秒"], "秒", flush=True)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
