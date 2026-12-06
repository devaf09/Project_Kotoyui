"""栞・向き付き対応の当て v0.1（掲示板 #509）の実行。

  python tools/i49zzzzz_shiori_carry_run.py --state <C の数.json> --input <入力.json> --out <出力.json> [--pairs <C の対.json>]
入力.json = {"問い": 文, "候補": [{"ID", "行", "文"}]}。人の読み（根拠かどうか）は入れない。解析器は GiNZA。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_shiori_carry as C  # noqa: E402
import i49zzzzz_shiori_roles as R  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pairs")
    a = ap.parse_args()
    with open(a.state, encoding="utf-8") as f:
        st = R.load(f.read())
    with open(a.input, encoding="utf-8") as f:
        inp = json.load(f)
    pairs = None
    if a.pairs:
        with open(a.pairs, encoding="utf-8") as f:
            pairs = json.load(f)
    from i49zzzzz_shiori_run import make_parse
    parse = make_parse()
    s = json.dumps(C.carry(st, inp["問い"], inp["候補"], parse, pairs), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
