"""属性で対象を選ぶ比べ v0.1（掲示板 #535・#536）の実行。採点の表は読まない。

  python tools/i49zzzzz_attr_surface_run.py --input <入力.jsonl> --board <語板.json> --out <出力.json> [--band D]
入力の 1 行 = {id, lines, …}。解析器は GiNZA。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49m_attr_base as AB  # noqa: E402
import i49zzzzz_attr_surface as A  # noqa: E402
import i49zzzzz_situation200 as S  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--board", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--band")
    a = ap.parse_args()
    items = S.load(a.input)
    with open(a.board, encoding="utf-8") as f:
        board = json.load(f)
    attr = AB.AttrBase(board)
    band = AB.AttrBase(board, bands=[a.band]) if a.band else None
    from i49zzzzz_shiori_run import make_parse
    res = A.run(items, make_parse(), attr, band)
    s = json.dumps(dict(版=A.VERSION, 入力の行数=len(items), 語板の属性の数=attr.n_attr, 語板の見出しの数=len(attr.by), 指定した帯=a.band, 出力=res), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(json.dumps({m: {"選べた": sum(v[m]["選んだ行"] is not None for v in res.values() if m in v)} for m in next(iter(res.values()))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
