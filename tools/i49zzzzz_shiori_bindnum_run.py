"""栞・番号の結び v0.1（掲示板 #491）の実行。

  python tools/i49zzzzz_shiori_bindnum_run.py --input <入力.json> --out <出力.json>
入力.json = {"組": {名: [{"出典", "文"}, {"出典", "文"}]}, "付番": {名: {出典: 番号}}, "後報": [{"ID", "文"}]}。解析器は使わない。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))

import i49zzzzz_shiori_bindnum as N  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        inp = json.load(f)
    rows = N.run(inp["組"], inp["付番"], inp["後報"])
    s = json.dumps(dict(版=N.VERSION, 次元=N.DIMS, 行=rows), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
