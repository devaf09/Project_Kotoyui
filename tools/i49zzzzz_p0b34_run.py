"""I49zzzzz P0-B の続き（掲示板 #358）: 同じ日誌・候補・会話で、文の波で読んだ答えと保存済みの従来方式の答えを並べる。読み方は `intervention/i49zzzzz_p0b34.py` の頭に書いた。

python tools/i49zzzzz_p0b34_run.py --writers <会話の表 …> --cards <場面の表> --log <日誌の表> --evidence <保存済みの根拠の表> [--out <数.json>]
会話・場面の表の読み方は run153 の道具と同じ。日誌の表は 作業・本文 の列だけ、根拠の表は ID・選んだ作業 の列だけを使う。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzzz_p0b34 as B  # noqa: E402
import i49zzzzz_writer_reference_run as RUN  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writers", nargs="+", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = RUN.load(a.writers, read_tsv(a.cards))
    ev = {x["ID"]: (x.get("選んだ作業") or "").strip() for x in read_tsv(a.evidence)}
    assert set(ev) == {r["ID"] for r in rows}, "根拠の表と会話の ID が合わない"
    logs = read_tsv(a.log)
    tasks = {c for r in rows for c in r["候補"]}
    assert tasks <= {x["作業"] for x in logs}, "日誌の無い候補が有る"
    m = B.measure(rows, ev, logs)
    m["会話"] = len(rows)
    s = json.dumps(m, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(s)
    print(s)


if __name__ == "__main__":
    main()
