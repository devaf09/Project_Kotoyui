"""I49zzzzz P0-B の続き（掲示板 #361）: 両方に通る版で波が断定した会話に、既存の聞き返し部品を繋ぐ。作りは `intervention/i49zzzzz_p0b35.py` の頭に書いた。

python tools/i49zzzzz_p0b35_run.py --writers <会話の表 …> --cards <場面の表> --log <日誌の表> [--out <数.json>] [--talk-out <掲示板用の会話例.json>] [--clear [--show ID …]]
--clear（#364）は意味に差の有る版の最初の一手（直接付いた・別に付いた・聞き返した）を数え、--talk-out に --show の ID の文入りの記録を出す。
--out は名札だけ（リポジトリ用）。--talk-out は文と名前がそのまま入る（リポジトリに入れない）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzzz_p0b35 as P  # noqa: E402
import i49zzzzz_writer_reference_run as RUN  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writers", nargs="+", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--out")
    ap.add_argument("--talk-out")
    ap.add_argument("--clear", action="store_true", help="#364: 意味に差の有る版に当てて最初の一手を数える")
    ap.add_argument("--show", nargs="*", default=[], help="--clear で文入りの短い記録を出す ID")
    a = ap.parse_args()
    rows = RUN.load(a.writers, read_tsv(a.cards))
    logs = read_tsv(a.log)
    assert {c for r in rows for c in r["候補"]} <= {x["作業"] for x in logs}, "日誌の無い候補が有る"
    if a.clear:
        m, first = P.measure_clear(rows, logs, set(a.show))
    else:
        m, first = P.measure(rows, logs)
    m["会話"] = len(rows)
    s = json.dumps(m, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(s)
    if a.talk_out:
        open(a.talk_out, "w", encoding="utf-8").write(json.dumps(first, ensure_ascii=False, indent=1, default=list))
    print(s)


if __name__ == "__main__":
    main()
