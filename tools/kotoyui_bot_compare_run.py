"""BOT の節目の比較: 同じ短い固定台本を、直前版の核と候補版の核に、経験が空の同じ初期条件で流して並べる（研究担当 #869・#874、開発用）。

  python tools/kotoyui_bot_compare_run.py --input <台本.json> --out <出力.json> [--cores 循環,語の性質] [--plugin tools/kotoyui_word_base_core.py]
台本.json = {"試行": [{"名": 名, "行": [行], "問い": 文}, ...]}。人が読んだ答え・期待は入れない（入っていたら止まる）。
試行ごと・核ごとに、新しい BOT（経験は空、1 日目）を作り、その試行の行だけを聞かせて問う（試行どうしは混ざらない）。
記録: 試行ごと・核ごとの 返事・種類・入口の回答・聞き返し・保留の理由・根拠・候補（場所の候補ごとの支持と割合。355 節で足した）、核の間で返事が同じか。
手で置いた値: 無し（並べ方だけ）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import runpy
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import kotoyui_bot as B  # noqa: E402

KEYS = ("返事", "種類", "回答", "聞き返し", "保留の理由", "根拠", "候補")


def run(spec, parse, cores):
    assert set(spec) == {"試行"}, sorted(spec)
    rows = []
    for tr in spec["試行"]:
        assert set(tr) <= {"名", "行", "問い"}, tr
        per = {}
        for c in cores:
            bot = B.Bot(parse=parse, core=c)
            for s in tr["行"]:
                bot.say(s)
            r = bot.ask(tr["問い"])
            per[c] = {k: r.get(k) for k in KEYS}
        rows.append(dict(名=tr.get("名"), 行=tr["行"], 問い=tr["問い"], 核ごと=per,
                         返事が核で同じ=len({json.dumps([per[c]["返事"], per[c]["種類"]], ensure_ascii=False) for c in cores}) == 1))
    return dict(核=list(cores), 試行=rows, 返事が違う試行=[r["名"] for r in rows if not r["返事が核で同じ"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cores", default="循環,語の性質")
    ap.add_argument("--plugin", action="append", default=[os.path.join(HERE, "kotoyui_word_base_core.py")])
    a = ap.parse_args()
    for f in a.plugin:
        runpy.run_path(f, init_globals=dict(kotoyui_bot=B))
    with open(a.input, "rb") as f:
        raw = f.read()
    spec = json.loads(raw.decode("utf-8"))
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(spec, B._real_parse(), a.cores.split(","))
    out = dict(版=B.VERSION, コミット=head, 経験の初期=" 空（各試行で新しい BOT、1 日目）".strip(),
               入力=dict(ファイル=os.path.basename(a.input), sha256=hashlib.sha256(raw).hexdigest()), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(dict(返事が違う試行=res["返事が違う試行"], 試行=[dict(名=r["名"], 返事={c: (r["核ごと"][c]["返事"], r["核ごと"][c]["種類"]) for c in res["核"]}) for r in res["試行"]]), ensure_ascii=False))


if __name__ == "__main__":
    main()
