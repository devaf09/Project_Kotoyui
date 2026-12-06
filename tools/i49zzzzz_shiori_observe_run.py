"""栞・観測器 v0.1（掲示板 #459）の実行。

  python tools/i49zzzzz_shiori_observe_run.py --input <例.json> --out <観測.jsonl>
例.json は [{"ID", "問い", "文": [{"出典ID", "本文"}]}]。候補・正解名・札は入れない。解析器は GiNZA（make_parse と同じ形）。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_shiori_observe as O  # noqa: E402
from i49zzzzz_shiori_run import make_parse  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        items = json.load(f)
    parse = make_parse()
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps(O.observe(it, parse), ensure_ascii=False, sort_keys=True) + "\n")
    print(json.dumps(dict(版=O.VERSION, 例=len(items)), ensure_ascii=False))


if __name__ == "__main__":
    main()
