"""解析の口（intervention/kotoyui_parser.py）の道具。

  python tools/kotoyui_parser_run.py count 控え.jsonl          控えの量（行、違う文、語、中身ごとの行）。本文は出さない。
  python tools/kotoyui_parser_run.py score 控え.jsonl --name 名  控えの出力を先生にして、中身「名」で読み直して採点する（数だけ）。
  python tools/kotoyui_parser_run.py due                        前回の見直しから 30 コミット過ぎたか（git のコミット数を数える）。
控えは本文を含むので、リポジトリの外に置く。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
import kotoyui_parser as P  # noqa: E402


def count(rows):
    by = {}
    for r in rows:
        by[r["口"]] = by.get(r["口"], 0) + 1
    words = sum(sum(len(s) for s in r["語"]) if r["分け"] else len(r["語"]) for r in rows)
    return dict(行=len(rows), 違う文=len({r["文"] for r in rows}), 語=words, 中身ごとの行=by)


def rescore(rows, parse, name):
    pairs, seen = [], set()
    for r in rows:
        if r["分け"] or r["文"] in seen:
            continue
        seen.add(r["文"])
        pairs.append((r["語"], parse(r["文"])))
    return dict(版=P.VERSION, 先生="控えの出力", 生徒=name, 合計=P.score(pairs))


def commits():
    shallow = subprocess.check_output(["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT).decode().strip()
    assert shallow != "true", "浅い写しなのでコミット数が合わない。履歴が全部有る所で数える"
    return int(subprocess.check_output(["git", "rev-list", "--count", "HEAD"], cwd=ROOT).decode().strip())


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("count", "score"):
        s = sub.add_parser(c)
        s.add_argument("log")
        if c == "score":
            s.add_argument("--name", required=True)
            s.add_argument("--plugin", action="append", default=[], help="中身を足すモジュール（register を呼ぶ物）")
    sub.add_parser("due")
    a = ap.parse_args()
    if a.cmd == "count":
        res = count(P.read_log(a.log))
    elif a.cmd == "score":
        for m in a.plugin:
            __import__(m)
        res = rescore(P.read_log(a.log), P.make(a.name, log=""), a.name)
    else:
        res = P.due(commits())
    sys.stdout.buffer.write((json.dumps(res, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
