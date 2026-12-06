"""栞・述語の読み出し v0.1（掲示板 #500）の実行。

  python tools/i49zzzzz_shiori_event_run.py --input <入力.json> --state <C の数.json> --out <出力.json>
入力.json = [{"ID", "文", "問い"}]。人が読んだ答えは入れない。解析器は GiNZA（make_parse と同じ形）。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_shiori_event as E  # noqa: E402
import i49zzzzz_shiori_roles as R  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        items = json.load(f)
    with open(a.state, encoding="utf-8") as f:
        st = R.load(f.read())
    from i49zzzzz_shiori_run import make_parse
    parse = make_parse()
    rows = [E.read_item(dict(ID=it["ID"], 文=it["文"]), it["問い"], st, parse) for it in items]
    s = json.dumps(dict(版=E.VERSION, 指紋=R.fingerprint(st), 行=rows), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
