"""状況波あり／なし v0.1（掲示板 #523）の実行。gold は読まない。

  python tools/i49zzzzz_situation200_run.py --input <入力.jsonl> --out <出力.json>
出力 = {版, 入力の行数, 出力: {id: {なし, あり}}}。LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))

import i49zzzzz_situation200 as S  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    items = S.load(a.input)
    res = S.run(items)
    s = json.dumps(dict(版=S.VERSION, 入力の行数=len(items), 出力=res), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(json.dumps(dict(版=S.VERSION, 入力の行数=len(items),
                          集計={m: dict(確定=sum(v[m]["状態"] == "確定" for v in res.values()), 保留=sum(v[m]["状態"] == S.HOLD for v in res.values())) for m in S.MODES}),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
