"""栞・肯否の照合 v0.2（掲示板 #561・#563・#565）の実行。

  python tools/i49zzzzz_shiori_yesno_run.py --input <入力.json> --out <出力.json>
入力.json = [{"ID", "行": [{"ID", "文"}], "問い"}]。人が読んだ答えは入れない。解析器は GiNZA（make_parse と同じ形）。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_shiori_yesno as Y  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        items = json.load(f)
    from i49zzzzz_shiori_run import make_parse
    s = json.dumps(Y.run(items, make_parse()), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
