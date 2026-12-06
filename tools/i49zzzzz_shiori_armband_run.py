"""栞・属性の表 v0.1（掲示板 #474）の実行。

  python tools/i49zzzzz_shiori_armband_run.py --items <items.json> --cond N|T --out <出力.jsonl>
items.json は [{"id", "本文": [{"id", "文"}], "問い": [{"id", "既読", "文"}]}]。札は読まない。解析器は GiNZA（make_parse と同じ形）。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_shiori_armband as A  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--cond", required=True, choices=["N", "T"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.items, encoding="utf-8") as f:
        items = json.load(f)
    from i49zzzzz_shiori_run import make_parse
    parse = make_parse()
    n = 0
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            for rec in A.run_item(it, parse, a.cond):
                f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
                n += 1
    print(json.dumps(dict(版=A.VERSION, 条件=a.cond, 記録=n), ensure_ascii=False))


if __name__ == "__main__":
    main()
