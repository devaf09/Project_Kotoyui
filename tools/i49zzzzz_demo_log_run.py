"""I49zzzzz 段 5 の下調べ: 短い実演日誌で教えた「物・動作 → 作業」を、対の会話の返事から読み出す。読み方は `intervention/i49zzzzz_demo_log.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzzz_demo_log_run.py --log <日誌の表 …> --parse <出す conllu>
             日誌の本文（sent_id = 日|ID）と、書き添えた句（sent_id = 句|ID|k、k は 1 始まり）を GiNZA（ja_ginza）で解析する。conllu は材料と同じ扱い。
  数える:    python tools/i49zzzzz_demo_log_run.py --log <日誌の表 …> --log_conllu <上の conllu> --writers <会話の表 …> --cards <場面の表> --conllu <会話の conllu> --out <数.json>
表: 日誌 = ID / 作業 / 本文 / 句（「；」区切りの短い句。「物を動作する」の形）。会話と場面の表は run151 と同じ形（対・版の列が有る物）。
根拠の語の表: 数える時の引数に --evidence <出す tsv> を足す。主の読み方（日誌の本文・和）の判定・点差・候補ごとに一致した鍵を書き出す（語が入るので PC・掲示板の中だけ）。
属性で数える: 数える時の引数に --content <content_boards.json> を足す。どちらの日誌にも完全一致しなかった返事の物を、語板の属性の近さで比べて 1 点足す読み方と、入れ替えの対照 3 つを出す（開発用）。--evidence を足すと、近い語の表を書き出す（語が入る）。
予測に使うのは、会話の最終発話と、候補（2 つの作業の名前）と、日誌だけ。版・正解は採点にだけ使う。出すのは数だけ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_demo_log as D  # noqa: E402
import i49zzzzz_writer_reference_run as RUN  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402


def phrases(row):
    return [p.strip() for p in row["句"].replace(";", "；").split("；") if p.strip()]


def parse(logs, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = [], []
    for r in logs:
        ids.append(f"日|{r['ID']}")
        texts.append(r["本文"])
        for k, p in enumerate(phrases(r), 1):
            ids.append(f"句|{r['ID']}|{k}")
            texts.append(p)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {s}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def entries(logs, sents):
    """→ (上限の entries, 自動の entries, conllu に無い文の数)。"""
    up, auto, missing = [], [], 0
    for r in logs:
        missing += f"日|{r['ID']}" not in sents
        auto.append({"作業": r["作業"], "語の並びたち": [sents.get(f"日|{r['ID']}", [])]})
        ps = []
        for k, _ in enumerate(phrases(r), 1):
            missing += f"句|{r['ID']}|{k}" not in sents
            ps.append(sents.get(f"句|{r['ID']}|{k}", []))
        up.append({"作業": r["作業"], "語の並びたち": ps})
    return up, auto, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", nargs="+", required=True)
    ap.add_argument("--parse")
    ap.add_argument("--log_conllu")
    ap.add_argument("--writers", nargs="+")
    ap.add_argument("--cards")
    ap.add_argument("--conllu")
    ap.add_argument("--out")
    ap.add_argument("--content", help="語板（content_boards.json）。渡すと、一致が消えた物を属性の近さから取り戻す読み方（開発用）だけを数える")
    ap.add_argument("--evidence", help="根拠の語の表を書き出す先（tsv。語が入るので材料と同じ扱い。標準出力には出さない）")
    a = ap.parse_args()
    logs = [r for p in a.log for r in read_tsv(p)]
    assert len({r["ID"] for r in logs}) == len(logs), "日誌の ID が重なっている"
    if a.parse:
        print(json.dumps({"語に切った文": parse(logs, a.parse)}, ensure_ascii=False))
        return
    ev = RUN.load(a.writers, read_tsv(a.cards))
    sents = T.read_conllu(a.conllu)
    missing = 0
    for r in ev:
        us = []
        for k, (who, text, _) in enumerate(r["発話"], 1):
            sid = f"発|{r['ID']}|{k}"
            missing += sid not in sents
            us.append((who, text, sents.get(sid, [])))
        r["発話"] = us
    up, auto, m2 = entries(logs, T.read_conllu(a.log_conllu))
    tasks = {c for r in ev for c in r["候補"]}
    if a.content:
        import numpy as np
        import i49m_attr_base as AB
        import i49zzzv_word_gate as G
        mem = D.memory(auto)
        attr = AB.AttrBase(json.load(open(a.content, encoding="utf-8")))
        lines = {t: [(w, D.POS_N) for w in sorted(mem[t]["物"])] for t in sorted(mem)}          # 語彙 = 日誌の物（作業の順）
        vocs = {f"{D.ATTR}": G.Vocab(lines, attr), f"{D.ATTR}・入れ替えの対照 1": G.Vocab(lines, attr, swap=True)}
        n = len(vocs[D.ATTR].words)
        for k in (2, 3):                                                                       # 乱数は使わない。黄金比の歩みで決めた幅だけ、語彙を回す
            v = G.Vocab(lines, attr)
            v.v = v.own[(np.arange(n) + max(1, int(n * ((k * G.PHI) % 1.0)))) % n]
            vocs[f"{D.ATTR}・入れ替えの対照 {k}"] = v
        res, recs = D.measure_attr(ev, mem, vocs)
        res = dict(conllu_に無い文=missing + m2, 会話の表=[os.path.basename(p) for p in a.writers], 日誌の表=[os.path.basename(p) for p in a.log],
                   語板の見出しの数=len(attr.by), 語彙の語=n, 日誌の物の種類=sum(len(mem[t]["物"]) for t in mem), **res)
        if a.evidence:
            with open(a.evidence, "w", encoding="utf-8", newline="\n") as f:
                f.write("ID\t版\t返事の物\t語板に有る\t候補 1\t候補 1 の近い語\t近さ 1\t候補 2\t候補 2 の近い語\t近さ 2\t加点先\n")
                for r in ev:
                    for x in recs[r["ID"]]:
                        f.write("\t".join(str(v) for v in (r["ID"], r["版"], x["語"], x["板に有る"], r["候補"][0], x["近い語"][0], x["近さ"][0], r["候補"][1], x["近い語"][1], x["近さ"][1], x["加点先"])) + "\n")
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    res = dict(conllu_に無い文=missing + m2, 会話の表=[os.path.basename(p) for p in a.writers], 日誌の表=[os.path.basename(p) for p in a.log], 日誌=len(logs),
               会話の候補に無い作業の日誌=sum(r["作業"] not in tasks for r in logs), 日誌の本文の字数={"最小": min(len(r["本文"]) for r in logs), "最大": max(len(r["本文"]) for r in logs)},
               **D.measure(ev, {"上限（書き添えた句）": D.memory(up), "自動（日誌の本文）": D.memory(auto)}))
    if a.evidence:
        ev_rows = D.evidence(ev, D.memory(auto))
        with open(a.evidence, "w", encoding="utf-8", newline="\n") as f:
            f.write("\t".join(ev_rows[0]) + "\n")
            for x in ev_rows:
                f.write("\t".join(str(v) for v in x.values()) + "\n")
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "行ごと"}, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
