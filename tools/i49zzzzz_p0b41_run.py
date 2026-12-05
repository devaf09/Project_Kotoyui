"""I49zzzzz P0-B の続き（掲示板 #402）: 同じ後報を用件の候補と記録の候補へ別々に当て、発話番号で並べる。作りは `intervention/i49zzzzz_p0b41.py` の頭に書いた。

python tools/i49zzzzz_p0b41_run.py --input <資料.json> [--out <名札と数.json>] [--talk-out <文入り.json>]
資料.json = {"会話": ID, "用件": [{"名", "問い", "日誌"}], "記録": [{"名", "文"}], "後報": [{"番号", "話者", "文"}]}。採点の読みは入れない。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_p0b41 as Q  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out")
    ap.add_argument("--talk-out")
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        inp = json.load(f)
    rows = Q.observe(inp)
    lab = dict(会話=inp["会話"], 注="実験側が二つの呼出しを並べた観測。記憶は書き換えない。", 行=Q.label(rows, inp))
    talk = dict(会話=inp["会話"], 注=lab["注"], 行=rows)
    if a.talk_out:
        with open(a.talk_out, "w", encoding="utf-8") as f:
            json.dump(talk, f, ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(lab, f, ensure_ascii=False, indent=1)
    print(json.dumps(lab, ensure_ascii=False))


if __name__ == "__main__":
    main()
