"""栞・仮番号の対照 v0.1（掲示板 #486）の実行。

  python tools/i49zzzzz_shiori_tentative_run.py --input <入力.json> --out <出力.json>
入力.json = {"出来事": [{"出典", "文"}], "条件": {名: {出典: 番号} か null}, "後報": [{"ID", "文" か null, "参考" か null}], "空の状態の後報": [同]}。
解析器は使わない。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))

import i49zzzzz_shiori_tentative as T  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        inp = json.load(f)
    rows = T.run(inp["出来事"], inp["条件"], inp["後報"], inp.get("空の状態の後報", []))
    out = dict(版=T.VERSION, 照合口=T.CUE, 行=rows, 入替えへの不変=T.invariance(rows, set(inp["条件"])), 不当な結合=T.wrong(rows))
    s = json.dumps(out, ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
