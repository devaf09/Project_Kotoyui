"""栞・出来事の照合 v0.1（掲示板 #503）の実行。

  python tools/i49zzzzz_shiori_match_run.py --input <入力.json> --out <出力.json>
入力.json = {"問い": 文, "並び": {名: [{"行", "文"}]}}。人が照合した根拠行は入れない。解析器は GiNZA。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_shiori_match as M  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        inp = json.load(f)
    from i49zzzzz_shiori_run import make_parse
    parse = make_parse()
    res = {name: M.match(inp["問い"], srcs, parse) for name, srcs in inp["並び"].items()}
    s = json.dumps(dict(版=M.VERSION, 問い=inp["問い"], 並び=res), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
