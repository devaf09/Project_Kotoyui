"""I49zzzzz: run147 の状態の読み方を固定し、対象の受け渡しだけを変えて読む。読み方は `intervention/i49zzzzz_task_reference.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzzz_task_reference_run.py --inputs <履歴と照会対象の表> --gold <採点の表> --parse <出す conllu>
             履歴を丸ごと（sent_id = 履|ID）と、発話ごとの中身（sent_id = 発|ID|k、k は 1 始まり）を GiNZA（ja_ginza）で解析する。conllu は材料と同じ扱い。
  数える:    python tools/i49zzzzz_task_reference_run.py --train <run147 の学びの表> --train_gold <run147 の正解の対応の表> --train_conllu <run147 の conllu>
               --inputs ... --gold ... --conllu <上の conllu> --out <数.json>
表: 入力 = ID / 履歴 / 照会対象。採点 = ID / 題材 / 条件 / 版 / 正解状態。ID で結ぶ。
予測に使うのは、履歴と照会対象と、同じ履歴を持つ照会の照会対象だけ。題材・条件・版・正解状態は採点・集計と、上限（人の対応を渡す）の組にだけ使う。出すのは数だけ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_task_reference as R  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402


def load_inputs(inputs, gold):
    by = {g["ID"]: g for g in gold}
    assert len(by) == len(gold), "採点の表の ID が重なっている"
    assert {r["ID"] for r in inputs} == set(by), "入力と採点の ID が揃わない"
    names = {}
    for r in inputs:
        names.setdefault(r["履歴"], []).append(r["照会対象"])
    out = []
    for r in inputs:
        g = by[r["ID"]]
        out.append(dict(ID=r["ID"], 履歴=r["履歴"], 照会対象=r["照会対象"], 対象たち=sorted(set(names[r["履歴"]])),
                        題材=g["題材"], 条件=g["条件"], 版=g["版"], 正解=g["正解状態"], 発話=[(a, b, []) for a, b in R.utterances(r["履歴"])]))
    return out


def parse(rows, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = [], []
    for r in rows:
        ids.append(f"履|{r['ID']}")
        texts.append(r["履歴"])
        for k, (_, b, _) in enumerate(r["発話"], 1):
            ids.append(f"発|{r['ID']}|{k}")
            texts.append(b)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {s}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", required=True)
    ap.add_argument("--gold", required=True)
    ap.add_argument("--train")
    ap.add_argument("--train_gold")
    ap.add_argument("--train_conllu")
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--out")
    a = ap.parse_args()
    ev = load_inputs(read_tsv(a.inputs), read_tsv(a.gold))
    if a.parse:
        print(json.dumps({"語に切った文": parse(ev, a.parse)}, ensure_ascii=False))
        return
    tg = {g["ID"]: g for g in read_tsv(a.train_gold)}
    tsents = T.read_conllu(a.train_conllu)
    train, missing = [], 0
    for r in read_tsv(a.train):
        sid = f"表|{r['ID']}"
        missing += sid not in tsents
        train.append(dict(状態=tg[r["ID"]]["状態"], 言い方の語=tsents.get(sid, [])))
    sents = T.read_conllu(a.conllu)
    for r in ev:
        missing += f"履|{r['ID']}" not in sents
        r["履歴の語"] = sents.get(f"履|{r['ID']}", [])
        us = []
        for k, (who, text, _) in enumerate(r["発話"], 1):
            sid = f"発|{r['ID']}|{k}"
            missing += sid not in sents
            us.append((who, text, sents.get(sid, [])))
        r["発話"] = us
    res = dict(conllu_に無い文=missing, 学びの表=os.path.basename(a.train), 入力の表=os.path.basename(a.inputs), 採点の表=os.path.basename(a.gold),
               学びの状態={s: sum(t["状態"] == s for t in train) for s in sorted({t["状態"] for t in train})}, **R.measure(train, ev))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    slim = {k: v for k, v in res.items() if k != "行ごと"}
    print(json.dumps(slim, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
