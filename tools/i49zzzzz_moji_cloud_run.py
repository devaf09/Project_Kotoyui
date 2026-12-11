"""文字の雲 v0.1 の試しの道具。3 つの試し（308 節）を同じ決まりで走らせる。乱数は使わない。

  python tools/i49zzzzz_moji_cloud_run.py --run sum|fit|step --out <出力の置き場> [--dim 2048]
sum  = 丸ごとの雲、足すだけ（1 回目）。fit = 丸ごとの雲、整える（2 回目）。step = 手繰る雲（3 回目）。
出力: <置き場>/summary_<run>.json（集計）と raw_<run>.json（式ごとの答え。生の出力）。
学習は 4 + 4 文字の式だけ。試しは学習に無い式、長さ違い、（step では）共通の文字が 2 つの MINUS。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_moji_cloud as C  # noqa: E402

NTE = 200
LENS = [(3, 4), (4, 3), (3, 3), (5, 4)]


def _put(res, raw, name, rows):
    res[name] = dict(数=len(rows), 丸ごと合う=sum(r["合う"] for r in rows))
    raw[name] = rows


def whole(w, fit):
    ntr = 2000
    tr_p, tr_m = C.gen("学習/＋", C.PLUS, ntr), C.gen("学習/ー", C.MINUS, ntr)
    te_p, te_m = C.gen("試し/＋", C.PLUS, NTE, avoid=tr_p), C.gen("試し/ー", C.MINUS, NTE, avoid=tr_m)
    lens = {f"{a}＋{b}": C.gen(f"試し/＋/{a}{b}", C.PLUS, NTE, a, b) for a, b in LENS}
    learn = C.whole_learn_fit if fit else C.whole_learn_sum
    res, raw = {}, {}

    def test(cloud, exs, bind):
        return [dict(左=e[0], 記号=e[1], 右=e[2], 正解=C.rule(*e), 出た=got, 合う=got == C.rule(*e),
                     正解で始まる=got.startswith(C.rule(*e))) for e in exs for got in [C.whole_ask(w, cloud, *e, bind)]]
    for bind in (False, True):
        b = "掛けて結ぶ" if bind else "位置に置く"
        cloud = learn(w, tr_p, bind)
        _put(res, raw, f"{b}/＋だけ学ぶ/＋ 学習に使った例", test(cloud, tr_p[:NTE], bind))
        _put(res, raw, f"{b}/＋だけ学ぶ/＋ 未使用", test(cloud, te_p, bind))
        for k, ex in lens.items():
            _put(res, raw, f"{b}/＋だけ学ぶ/長さ {k}", test(cloud, ex, bind))
            res[f"{b}/＋だけ学ぶ/長さ {k}"]["正解で始まる"] = sum(r["正解で始まる"] for r in raw[f"{b}/＋だけ学ぶ/長さ {k}"])
        cloud = learn(w, tr_p + tr_m, bind)
        _put(res, raw, f"{b}/混ぜて学ぶ/＋ 未使用", test(cloud, te_p, bind))
        _put(res, raw, f"{b}/混ぜて学ぶ/ー 学習に使った例", test(cloud, tr_m[:NTE], bind))
        _put(res, raw, f"{b}/混ぜて学ぶ/ー 未使用", test(cloud, te_m, bind))
        res[f"{b}/混ぜて学ぶ/ー 未使用"]["抜くはずの文字を出した"] = sum(
            bool(set(r["左"]) & set(r["右"]) & set(r["出た"])) for r in raw[f"{b}/混ぜて学ぶ/ー 未使用"])
    return dict(学習=ntr, 試し=NTE), res, raw


def step(w):
    ntr = 500
    tr = {op: C.gen("学習/" + op, op, ntr) for op in C.OPS}
    tests = {"＋ 未使用 4＋4": C.gen("試し/＋", C.PLUS, NTE, avoid=tr[C.PLUS]), "ー 未使用 4＋4": C.gen("試し/ー", C.MINUS, NTE, avoid=tr[C.MINUS])}
    for a, b in LENS + [(8, 8)]:
        for op in C.OPS:
            tests[f"{op} 長さ {a}＋{b}"] = C.gen(f"試し/{op}/{a}{b}", op, NTE, a, b)
    tests["ー 共通が 2 つ 4＋4"] = C.gen("試し/ー/共通2", C.MINUS, NTE, shared=2)
    res, raw = {}, {}
    for bind in (False, True):
        b = "掛けて結ぶ" if bind else "足すだけ"
        cloud = C.step_learn(w, tr[C.PLUS] + tr[C.MINUS], bind)
        for name, exs in tests.items():
            rows = []
            for e in exs:
                got, acts = C.step_ask(w, cloud, *e, bind)
                rows.append(dict(左=e[0], 記号=e[1], 右=e[2], 正解=C.rule(*e), 出た=got, 合う=got == C.rule(*e), 動作=acts))
            _put(res, raw, b + "/" + name, rows)
            if name.startswith("ー"):
                res[b + "/" + name]["抜くはずの文字を出した"] = sum(bool(set(r["左"]) & set(r["右"]) & set(r["出た"])) for r in rows)
            else:
                rep = [r for r in rows if len(set(r["左"] + r["右"])) < len(r["左"] + r["右"])]
                res[b + "/" + name]["同じ文字を含む例"] = [len(rep), sum(r["合う"] for r in rep)]
    return dict(学習=ntr, 試し=NTE), res, raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, choices=["sum", "fit", "step"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--dim", type=int, default=C.D)
    a = ap.parse_args()
    w = C.Waves(a.dim)
    conf, res, raw = step(w) if a.run == "step" else whole(w, a.run == "fit")
    os.makedirs(a.out, exist_ok=True)
    head = dict(版=C.VERSION, 試し=a.run, 設定=dict(conf, D=a.dim, SHIFT=C.SHIFT, LAM=C.LAM, 文字=len(C.KANA)))
    json.dump(dict(head, 集計=res), open(os.path.join(a.out, f"summary_{a.run}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(dict(head, 式ごと=raw), open(os.path.join(a.out, f"raw_{a.run}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for k, v in res.items():
        print(k, v)


if __name__ == "__main__":
    main()
