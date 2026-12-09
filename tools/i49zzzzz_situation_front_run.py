"""問いの入口 v0.3（掲示板 #568・#569・#574・#579）の実行。

  python tools/i49zzzzz_situation_front_run.py --input <入力.jsonl> --out <出力.json> [--version v0.3|v0.4|v0.5|v0.7|v0.9]（既定は v0.3）
入力.jsonl の 1 行 = {"id", "lines", "question"}（状況波あり／なし と同じ形）。人が読んだ答えは入れない。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_situation200 as S  # noqa: E402
import i49zzzzz_situation_front as F  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="v0.3", choices=("v0.3", "v0.4", "v0.5", "v0.7", "v0.9"))
    a = ap.parse_args()
    from i49zzzzz_shiori_run import make_parse
    s = json.dumps(F.run(S.load(a.input), make_parse(), version={"v0.4": F.VERSION4, "v0.5": F.VERSION5, "v0.7": F.VERSION7, "v0.9": F.VERSION9}.get(a.version)), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
