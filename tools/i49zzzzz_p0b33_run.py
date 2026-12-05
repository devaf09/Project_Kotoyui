"""I49zzzzz P0-B の続き（掲示板 #351）: run153・run154 の会話で、板の答えと保存済みの日誌の答えを並べる。読み方は `intervention/i49zzzzz_p0b33.py` の頭に書いた。

python tools/i49zzzzz_p0b33_run.py --writers <会話の表 …> --cards <場面の表> --conllu <会話の conllu> --evidence <保存済みの根拠の表> [--out <数.json>]
会話・場面の表・conllu の読み方は run153 の道具（`i49zzzzz_demo_log_run.py`）と同じ。根拠の表は ID と「選んだ作業」の列だけを使う。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_p0b33 as B  # noqa: E402
import i49zzzzz_writer_reference_run as RUN  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writers", nargs="+", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--conllu", required=True)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = RUN.load(a.writers, read_tsv(a.cards))
    sents = T.read_conllu(a.conllu)
    missing = 0
    for r in rows:
        us = []
        for k, (who, text, _) in enumerate(r["発話"], 1):
            sid = f"発|{r['ID']}|{k}"
            missing += sid not in sents
            us.append((who, text, sents.get(sid, [])))
        r["発話"] = us
    ev = {x["ID"]: (x.get("選んだ作業") or "").strip() for x in read_tsv(a.evidence)}
    assert set(ev) == {r["ID"] for r in rows}, "根拠の表と会話の ID が合わない"
    m = B.measure(rows, ev)
    m["conllu_に無い発話"] = missing
    m["会話"] = len(rows)
    s = json.dumps(m, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(s)
    print(s)


if __name__ == "__main__":
    main()
