"""時の欄を最小の認知循環の入口の横に置き、欄が循環の記録まで届くかを確かめる（研究担当 #1049、測る側の claude、開発用）。

  python tools/kotoyui_time_slot_loop_run.py --out 出力.json [--words 語.json]

同じ写しの小さな認知循環（i49zzzzz_small_loop.run）を 2 通り流す: 元の核（time なし）と、時の欄つき（time=True）。
例は 393 節の ④（報告の日＋昨日）、⑩（基準に成り得る出来事が 2 つ）、時と場所の対照 1 組（⑥ 右に／⑦ 三日後に）。
各例とも、行を全部聞いた後に 393 節の問い 2 つ。同じ台本を 2 日続けて流す（2 日目に欄の出典が重ならないかを見る）。
見る事:
  同じさ   回答・判断・聞き返し・経験・保留の理由が、元の核と時の欄つきで同じか（時の欄の欄そのものを除いて比べる）。
  届いた欄 行と問いの時の原文・掛かる先・候補・行の番号が、部品を直接呼んだ値（393 節と同じ呼び方）と、
           循環の記録・覗き口の値とで同じか。
  報告の日 報告の日が別の欄のまま、確定した日が「未解決」のまま届くか。
  重なり   2 日目の記録の欄の行の数が 1 日目と同じか（前の日の欄を持ち越して重ねていないか）。
手で置いた値: 例と問いの文（393 節のまま）、2 日続けて流す事。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import i49_time_slot as TS  # noqa: E402
import i49zzzzz_probe as P  # noqa: E402
import i49zzzzz_small_loop as L  # noqa: E402
import kotoyui_time_slot_run as R  # noqa: E402

VERSION = "時の欄と循環のつなぎの確かめ v0.1"
CASES = ("④", "⑩", "⑥", "⑦")
SAME_KEYS = ("入口の回答", "回答の出所", "保留の理由", "保留の内訳", "根拠", "聞き返し", "判断", "経験", "未確認", "受けた行")


def steps(k, names):
    return [{"行": R.fill(s, names)} for s in R.EXAMPLES[k]] + [{"問い": R.fill(q, names)} for q in R.QUESTIONS]


def direct(k, names, parse):
    done = []
    for i, s in enumerate(R.EXAMPLES[k], 1):
        done.append(TS.read_line(i, parse(R.fill(s, names)), done))
    return done, [TS.read_line("問い", parse(R.fill(q, names)), done) for q in R.QUESTIONS]


def key(slot_line):
    return [(x["行"], x["句"], x["掛かる先"], tuple(x["候補"]), x["確定した日"],
             tuple(e["行"] for e in x.get("基準の候補", {}).get("先の出来事", [])),
             tuple(r["句"] for r in x.get("基準の候補", {}).get("報告の日", []))) for x in slot_line["欄"]]


def run(names, parse):
    res = dict(版=VERSION, 部品=TS.VERSION, 循環=L.VERSION, 例={})
    for k in CASES:
        st = steps(k, names)
        base = L.run([st, st], parse)
        with P.watch() as marks:
            got = L.run([st, st], parse, time=True)
        lines, qs = direct(k, names, parse)
        same, reach, report, overlap = [], [], [], []
        for d, (rb, rt) in enumerate(zip(base["日ごと"], got["日ごと"]), 1):
            for qi, (a, b) in enumerate(zip(rb, rt)):
                diff = [x for x in SAME_KEYS if json.dumps(a.get(x), ensure_ascii=False, default=str) != json.dumps(b.get(x), ensure_ascii=False, default=str)]
                same.append(dict(日=d, 問い=qi + 1, 違う欄=diff))
                ts = b["時の欄"]
                reach.append(dict(日=d, 問い=qi + 1, 行の欄が同じ=[key(x) for x in ts["行ごと"]] == [key(x) for x in lines],
                                  問いの欄が同じ=key(ts["問い"]) == key(qs[qi]), 行の数=len(ts["行ごと"]),
                                  句=[x["句"] for ln in ts["行ごと"] for x in ln["欄"]], 問いの句=[x["句"] for x in ts["問い"]["欄"]]))
                report.append(dict(日=d, 問い=qi + 1, 報告の日=[(r["行"], r["句"]) for ln in ts["行ごと"] for r in ln["報告の日"]],
                                   確定した日=sorted({x["確定した日"] for ln in ts["行ごと"] for x in ln["欄"]} | {x["確定した日"] for x in ts["問い"]["欄"]})))
            overlap.append(dict(日=d, 行の数=[len(r["時の欄"]["行ごと"]) for r in rt]))
        pm = P.at(marks, L.PT_TIME)
        probe_same = [key(x) for x in pm[0]["行ごと"]] == [key(x) for x in lines] if pm else False
        res["例"][k] = dict(同じさ=same, 届いた欄=reach, 報告の日=report, 重なり=overlap, 覗き口の印の数=len(pm), 覗き口の欄が同じ=probe_same,
                           回答=[[r["入口の回答"] for r in day] for day in got["日ごと"]], 判断=[[r["判断"]["種類"] for r in day] for day in got["日ごと"]])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 入れ物A, 鞄, 場所A, 場所C} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    names = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄", 場所A="場所A", 場所C="場所C")
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            names.update(json.load(f))
    import kotoyui_parser as KP
    res = run(names, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    sym = {names[k]: k for k in ("物", "入れ物A", "鞄", "場所A", "場所C")}

    def m(x):
        s = json.dumps(x, ensure_ascii=False, default=str)
        for real, sy in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            s = s.replace(real, sy)
        return s
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, sha)).encode("utf-8"))
    for k, e in res["例"].items():
        o.write(m(dict(例=k, 違う欄=sorted({x for s in e["同じさ"] for x in s["違う欄"]}), 回答=e["回答"], 判断=e["判断"],
                       行の欄が同じ=all(r["行の欄が同じ"] for r in e["届いた欄"]), 問いの欄が同じ=all(r["問いの欄が同じ"] for r in e["届いた欄"]),
                       重なり=e["重なり"], 覗き口=[e["覗き口の印の数"], e["覗き口の欄が同じ"]])).encode("utf-8") + b"\n")
        r0 = e["届いた欄"][0]
        o.write(m(dict(例=k, 句=r0["句"], 問いの句=[r["問いの句"] for r in e["届いた欄"][:2]], 報告の日=e["報告の日"][0]["報告の日"],
                       確定した日=sorted({x for r in e["報告の日"] for x in r["確定した日"]}))).encode("utf-8") + b"\n")


if __name__ == "__main__":
    main()
