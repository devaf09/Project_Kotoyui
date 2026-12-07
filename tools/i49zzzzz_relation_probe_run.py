"""関係の窓口 v0.1（補助付き診断）の実行。

  python tools/i49zzzzz_relation_probe_run.py --input <入力.json> --out <出力.json>
入力.json = [{ID, 個体, 関係, 問い}] の並び。人が読んだ答えは入れない。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_relation_probe as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        items = json.load(f)
    s = json.dumps(P.run(items), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
