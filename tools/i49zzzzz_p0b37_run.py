"""I49zzzzz P0-B の続き（掲示板 #373）: 聞き返し直後の返事を、日誌照合・波 2 方式・参考の固有の手掛かりに渡して並べる。作りは `intervention/i49zzzzz_p0b37.py` の頭に書いた。

python tools/i49zzzzz_p0b37_run.py --writers <会話の表 …> --cards <場面の表> --log <日誌の表> --log_conllu <日誌の conllu（117 節と同じ物）>
    --pick ID --answers 文 … --wants 人の読み …（作業名 か 保留。採点にだけ使う） [--out <数.json>] [--talk-out <文入り.json>]
返事は GiNZA（ja_ginza）で語に切る（日誌の conllu と同じ列の取り方）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_demo_log_run as DL  # noqa: E402
import i49zzzzz_p0b37 as Q  # noqa: E402
import i49zzzzz_writer_reference_run as RUN  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402


def to_toks(doc):
    """GiNZA の文 → [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)]（`read_conllu` と同じ形）。"""
    out = []
    for i, t in enumerate(doc, 1):
        head = 0 if t.head.i == t.i else t.head.i - doc[0].i + 1
        out.append((i, t.lemma_, t.pos_, head, t.dep_, t.text))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writers", nargs="+", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--log_conllu", required=True)
    ap.add_argument("--pick", required=True)
    ap.add_argument("--answers", nargs="+", required=True)
    ap.add_argument("--wants", nargs="+", required=True)
    ap.add_argument("--out")
    ap.add_argument("--talk-out")
    a = ap.parse_args()
    assert len(a.answers) == len(a.wants), "台詞と人の読みの数が違う"
    rows = RUN.load(a.writers, read_tsv(a.cards))
    row = next(x for x in rows if x["ID"] == a.pick)
    assert all(w in row["候補"] or w == Q.HOLD for w in a.wants), "人の読みが候補にも保留にも無い"
    logs = read_tsv(a.log)
    _, auto, _ = DL.entries(logs, T.read_conllu(a.log_conllu))
    assert all(e["語の並びたち"][0] for e in auto), "日誌の本文が conllu に無い"
    mem = Q.journal_memory(auto)
    import spacy
    nlp = spacy.load("ja_ginza")
    answers = [(t, to_toks(doc)) for t, doc in zip(a.answers, nlp.pipe(a.answers))]
    lab, raw = Q.measure(row, logs, mem, answers, a.wants)
    s = json.dumps(lab, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(s)
    if a.talk_out:
        open(a.talk_out, "w", encoding="utf-8").write(json.dumps(raw, ensure_ascii=False, indent=1, default=list))
    print(s)


if __name__ == "__main__":
    main()
