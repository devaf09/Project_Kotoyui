"""出どころの比べの観測の道具（掲示板 #631 の順番 2。試験部品の診断と、通常の入口 v0.4 の表示を別の欄に並べる）。

  python tools/i49zzzzz_source_wave_run.py --input <仕様.json> --out <出力.json> [--front v0.4|v0.5]（通常の入口の欄の版。既定は v0.4）
仕様.json = {"初期": [行...], "条件": {名前: [行...]}, "最後": [行...], "問い": 文, "入れ替え": [語, 語]}
人が読んだ答え・期待は入れない（入っていたら止まる）。入れ替え = 2 つの語を全部の行で入れ替えた版も同じ様に流す。
観測点: 初期（初期の行の後）と 追加後（条件の行と最後の行の後）。数え方は 話者（対照）と 出どころ の 2 つ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
ALLOWED = {"初期", "条件", "最後", "問い", "入れ替え"}


def swap(text, a, b):
    return text.replace(a, "\0").replace(b, a).replace("\0", b)


def observe(spec, SW, F, parse, front_version=None):
    front_version = front_version or F.VERSION4
    assert set(spec) <= ALLOWED, sorted(set(spec) - ALLOWED)
    out = {}
    worlds = [("元", lambda s: s)]
    if spec.get("入れ替え"):
        a, b = spec["入れ替え"]
        worlds.append(("入れ替え", lambda s: swap(s, a, b)))
    for wname, fn in worlds:
        q = fn(spec["問い"])
        first = [fn(s) for s in spec["初期"]]
        for cname, mid in spec["条件"].items():
            lines = first + [fn(s) for s in mid + spec["最後"]]
            rec = dict(行の数=len(lines), 数え方={})
            for mode in SW.MODES:
                st = SW.new(mode)
                for i, s in enumerate(lines):
                    st = SW.receive(st, dict(ID=str(i + 1), 文=s), parse)
                    if i + 1 == len(first):
                        start = SW.read(st, q, parse)
                rec["数え方"][mode] = dict(初期=start, 追加後=SW.read(st, q, parse), 受けた記録=st["記録"],
                                        説明の読み={k: v for k, v in st["説明"].items()})
            front = F.ANSWERS[front_version](dict(id=wname + "・" + cname, lines=lines, question=q), parse)
            rec["通常の入口"] = dict(版=front_version, 返事の宛先=front["返事の宛先"], 回答の出所=front["回答の出所"], 回答=front["回答"],
                                保留の理由=front.get("保留の理由"), 回答の根拠=front["根拠"], 思考の波=front.get("思考の波"))
            out[wname + "・" + cname] = rec
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--front", default="v0.4", choices=("v0.4", "v0.5"))
    a = ap.parse_args()
    import i49zzzzz_situation_front as F
    import i49zzzzz_source_wave as SW
    from i49zzzzz_shiori_run import make_parse
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    fv = F.VERSION5 if a.front == "v0.5" else F.VERSION4
    res = dict(版=SW.VERSION, 波の版=SW.T.VERSION, 入口の版=fv, 観測=observe(spec, SW, F, make_parse(), fv))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for k, r in res["観測"].items():
        for m, d in r["数え方"].items():
            x = d["追加後"]
            print(k, m, x["状態"], [(c["場所"], c["支持"]) for c in x["候補"]], "差", x["支持の差"], "比", x["支持の比"])
        print(k, "入口", r["通常の入口"]["回答の出所"], r["通常の入口"]["回答"], r["通常の入口"]["保留の理由"])


if __name__ == "__main__":
    main()
