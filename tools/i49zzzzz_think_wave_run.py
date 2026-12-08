"""思考の波の経路 v0.1 の観測の道具（完成試験 v1 の仕様のファイルをそのまま使う。試験部品の診断で、通常の入口の結果ではない）。

  python tools/i49zzzzz_think_wave_run.py --input <仕様.json> --out <出力.json> [--waits 0,16,256,1024,4096]
仕様.json は tools/i49zzzzz_cycle_run.py と同じ形。人が読んだ答え・期待は入れない。
観測点: 初期 / 各分岐の 直後・後の入力の後 / 各分岐の直後から n 刻み待った後（--waits の各 n）/ 未見の元の各分岐の直後から未見の各世界。
各観測点で、問いの前の状態の書き出し（summary）と、問いごとの読み（read）を出す。状態は分岐ごとに複製から足す。問いは状態を変えない。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)


def observe(spec, waits, T, parse):
    def feed(state, n, lines):
        for i, s in enumerate(lines):
            state = T.receive(state, dict(ID=str(n + i + 1), 文=s), parse)
        return state, n + len(lines)

    def point(state, questions):
        return dict(問いの前の状態=T.summary(state), 受けた記録=state["記録"], 問い={q: T.read(state, q, parse) for q in questions})

    qs = spec["問い"]
    s0, n0 = feed(T.new(), 0, spec["初期"])
    out = {"初期": point(s0, spec.get("初期の問い", qs))}
    kept = {}
    for name, new in spec["分岐"].items():
        s1, n1 = feed(s0, n0, new)
        kept[name] = (s1, n1)
        out[name + "・直後"] = point(s1, qs)
        s2, _ = feed(s1, n1, spec.get("後の入力", []))
        out[name + "・後の入力の後"] = point(s2, qs)
        for w in waits:
            if w:
                out["%s・直後から %d 刻み待った後" % (name, w)] = point(T.wait(s1, w), qs)
    for name in spec.get("未見の元", []):
        s1, n1 = kept[name]
        for u, new in spec.get("未見", {}).items():
            s3, _ = feed(s1, n1, new)
            out[name + "・" + u] = point(s3, spec["未見の問い"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--waits", default="0,16,256,1024,4096")
    a = ap.parse_args()
    import i49zzzzz_think_wave as T
    from i49zzzzz_shiori_run import make_parse
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    waits = [int(x) for x in a.waits.split(",") if x.strip()]
    res = observe(spec, waits, T, make_parse())
    s = json.dumps(dict(版=T.VERSION, 待ち=waits, 判定の幅=T.MARGIN, 観測点=res), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
