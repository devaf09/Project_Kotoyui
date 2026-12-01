"""I49zzzz: 対象に掛かる述語と後ろの言い方から、状態を学ぶ。読み方は `intervention/i49zzzz_target_verb.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzz_target_verb_run.py --train <学びの表> --eval <評価の表> --gold <正解の対応の表> --parse <出す conllu>
             照会ごとの文（sent_id = 文|ID）と、人の「述語と後続表現」（sent_id = 表|ID）を GiNZA（ja_ginza）で解析する。conllu は材料と同じ扱い。
  数える:    python tools/i49zzzz_target_verb_run.py --train ... --eval ... --gold ... --conllu <上の conllu> --out <数.json>
表: 学び・評価 = ID / 題材 / 文 / 照会対象。正解の対応 = ID / 節位置 / 述語と後続表現 / 状態。ID で結ぶ。
予測に使うのは、A = 照会対象と人の述語側の言い方、B = 文と照会対象だけ。ID・題材・節位置・状態は採点と集計にだけ使う。出すのは数だけ。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzz_target_verb as T  # noqa: E402


def read_tsv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f, delimiter="\t")]


def join(rows, gold):
    by = {g["ID"]: g for g in gold}
    out = []
    for r in rows:
        g = by[r["ID"]]
        out.append(dict(ID=r["ID"], 題材=r["題材"], 文=r["文"], 照会対象=r["照会対象"], 状態=g["状態"], 人の言い方=g["述語と後続表現"], 節位置=g["節位置"]))
    return out


def parse(rows, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = [], []
    for r in rows:
        ids += [f"文|{r['ID']}", f"表|{r['ID']}"]
        texts += [r["文"], r["人の言い方"]]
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
    ap.add_argument("--train", required=True)
    ap.add_argument("--eval", required=True)
    ap.add_argument("--gold", required=True)
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--out")
    a = ap.parse_args()
    gold = read_tsv(a.gold)
    tr, ev = join(read_tsv(a.train), gold), join(read_tsv(a.eval), gold)
    assert len({g["ID"] for g in gold}) == len(gold), "正解の対応の ID が重なっている"
    if a.parse:
        print(json.dumps({"語に切った文": parse(tr + ev, a.parse)}, ensure_ascii=False))
        return
    sents = T.read_conllu(a.conllu)
    missing = 0
    for r in tr + ev:
        for key, k in (("文の語", "文"), ("言い方の語", "表")):
            sid = f"{k}|{r['ID']}"
            missing += sid not in sents
            r[key] = sents.get(sid, [])
    res = dict(conllu_に無い文=missing, 学びの表=os.path.basename(a.train), 評価の表=os.path.basename(a.eval), 正解の表=os.path.basename(a.gold),
               学びと評価で題材が重なる=sorted({r["題材"] for r in tr} & {r["題材"] for r in ev}) != [], 学びと評価で照会対象が重なる=len({r["照会対象"] for r in tr} & {r["照会対象"] for r in ev}),
               状態の数={"学び": {s: sum(r["状態"] == s for r in tr) for s in sorted({r["状態"] for r in tr})}, "評価": {s: sum(r["状態"] == s for r in ev) for s in sorted({r["状態"] for r in ev})}},
               **T.measure(tr, ev))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    slim = {k: v for k, v in res.items() if k != "行ごと"}
    print(json.dumps(slim, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
