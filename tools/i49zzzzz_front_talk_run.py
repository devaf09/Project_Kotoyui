"""問いの入口 v0.6・v0.7（状態の持ち越し）の観測の道具。完成試験 v1 の仕様のファイルをそのまま使う。

  python tools/i49zzzzz_front_talk_run.py --input <仕様.json> --out <出力.json> [--waits 16,256,1024,4096] [--version v0.6|v0.7]
仕様.json は tools/i49zzzzz_cycle_run.py と同じ形。人が読んだ答え・期待は入れない。
観測点: 初期 / 各分岐の 直前（= 初期）・直後・後の入力の後 / 各分岐の直後から n 刻み待った後（--waits の各 n）/ 未見の元の各分岐の直後から未見の各世界。
各観測点で、問いごとに「持ち越し」= 会話の状態を持ち越した入口（F.ask）の出力を出す。状態は分岐ごとに複製から足す。問いは状態を変えない。
待ちの無い観測点では「作り直しと同じか」= その点までの全行を v0.5（F.answer5）に与えた出力と、回答・回答の出所・根拠・保留の理由・思考の波 が同じかも出す。
手で置いた値: 無し（観測点の並べ方と、待ちの刻みの既定だけ）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
SAME = ("回答", "回答の出所", "根拠", "保留の理由", "思考の波")


def observe(spec, waits, F, parse, version=None):
    def feed(talk, lines):
        for s in lines:
            talk = F.hear(talk, s, parse)
        return talk

    def point(talk, questions, compare=True):
        out = {}
        for q in questions:
            a = F.ask(talk, q, parse)
            rec = dict(持ち越し=a)
            if compare:
                b = F.answer5(dict(id=None, lines=talk["行"], question=q), parse)
                rec["作り直しと同じか"] = all(a[k] == b[k] for k in SAME)
            out[q] = rec
        return dict(受けた行=list(talk["行"]), 刻み=int(talk["波"]["器"].t), 待った刻み=talk["待った刻み"], 問い=out)

    qs = spec["問い"]
    t0 = feed(F.open_talk(version=version), spec["初期"])
    out = {"初期": point(t0, spec.get("初期の問い", qs))}
    kept = {}
    for name, new in spec["分岐"].items():
        out[name + "・直前"] = point(t0, qs)
        t1 = feed(t0, new)
        kept[name] = t1
        out[name + "・直後"] = point(t1, qs)
        out[name + "・後の入力の後"] = point(feed(t1, spec.get("後の入力", [])), qs)
        for w in waits:
            if w:
                out["%s・直後から %d 刻み待った後" % (name, w)] = point(F.wait(t1, w), qs, compare=False)
    for name in spec.get("未見の元", []):
        for u, new in spec.get("未見", {}).items():
            out[name + "・" + u] = point(feed(kept[name], new), spec["未見の問い"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--waits", default="16,256,1024,4096")
    ap.add_argument("--version", default="v0.6", choices=("v0.6", "v0.7"))
    a = ap.parse_args()
    import i49zzzzz_situation_front as F
    from i49zzzzz_shiori_run import make_parse
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    waits = [int(x) for x in a.waits.split(",") if x.strip()]
    ver = F.VERSION7 if a.version == "v0.7" else F.VERSION6
    res = dict(入口の版=ver, 待ちの刻み=waits, 観測点=observe(spec, waits, F, make_parse(), ver))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    n = same = 0
    for name, p in res["観測点"].items():
        for q, r in p["問い"].items():
            x = r["持ち越し"]
            if "作り直しと同じか" in r:
                n += 1
                same += bool(r["作り直しと同じか"])
            w = x["思考の波"]
            print(name, "|", q, "|", x["回答の出所"], "|", x["回答"], "|", x["保留の理由"], "|",
                  [(c["場所"], c["支持"]) for c in w["候補"]] if w else None, "| 差", w["支持の差"] if w else None)
    print("作り直しと同じ: %d / %d" % (same, n))


if __name__ == "__main__":
    main()
