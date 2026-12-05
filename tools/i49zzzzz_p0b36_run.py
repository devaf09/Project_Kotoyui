"""I49zzzzz P0-B の続き（掲示板 #367）: 178・179 節の保存済み出力から、波が一致したら進み、割れたら一度尋ねる案を机上で再集計する。作りは `intervention/i49zzzzz_p0b36.py` の頭に書いた。

python tools/i49zzzzz_p0b36_run.py --orig <p0b34 の run153 の出力.json> --para <p0b34 の run154 の出力.json> --both <p0b35 の run153 の出力.json> [--out <数.json>]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_p0b36 as D  # noqa: E402


def load(p):
    return json.load(open(p, encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True)
    ap.add_argument("--para", required=True)
    ap.add_argument("--both", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    m = dict(注="机上の再集計（開発用の目安）。実際に質問を出した件数ではない。",
             原文_差の有る版=D.recount_clear(load(a.orig)["行ごと"]),
             言い換え_差の有る版=D.recount_clear(load(a.para)["行ごと"]),
             両方に通る版=D.recount_both(load(a.both)["両方に通る版の全部"]["行ごと"]))
    s = json.dumps(m, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(s)
    print(s)


if __name__ == "__main__":
    main()
