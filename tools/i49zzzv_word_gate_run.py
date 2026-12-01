"""I49zzzv: 意味の入口を語板の属性で確かめる道具（語だけ）。読み方は `intervention/i49zzzv_word_gate.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzv_word_gate_run.py --lines <行の表.tsv> --q17 <問いの表.tsv> --parse <出す conllu>
             棚の行と問いの文を GiNZA（ja_ginza）で解析して conllu にする。sent_id は「行|作品ID|行の番号」「問|問ID」。
  数える:    python tools/i49zzzv_word_gate_run.py --lines <行の表.tsv> --q17 <問いの表.tsv> --conllu <上の conllu> --content <content_boards.json> --out <数.json> [--examples <例.json>] [--k 10] [--picks 6]
出す数（--out）には、語そのものを入れない（数と問いの ID だけ）。黄金比の歩みで選んだ例（語が入る）は --examples の別のファイルに出す（リポジトリには入れない）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49m_attr_base as AB  # noqa: E402
import i49zzzl_word_scene as L  # noqa: E402
import i49zzzv_word_gate as G  # noqa: E402
from i49zzzt_q17_run import read_table  # noqa: E402
from i49zzzt_tree_run import golden, read_lines  # noqa: E402


def sentences(rows, table):
    for b, _, k, ln in rows:
        yield f"行|{b}|{k}", ln
    for r in table:
        yield f"問|{r['問ID']}", r["問い"]


def parse(rows, table, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = zip(*sentences(rows, table))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for sid, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {sid}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def load(rows, table, toks):
    """→ (lines = {行の位置: 語の並び}, queries = [dict(id, row, toks)])。"""
    pos = {(b, k): i for i, (b, _, k, _) in enumerate(rows)}
    lines = {i: toks.get(f"行|{b}|{k}", []) for (b, k), i in pos.items()}
    queries = [dict(id=r["問ID"], row=pos[(r["作品ID"], int(r["正解行"]))], toks=toks.get(f"問|{r['問ID']}", [])) for r in table]
    return lines, queries


def run(lines, queries, attr, k=10, picks=6):
    voc, swp = G.Vocab(lines, attr), G.Vocab(lines, attr, swap=True)
    n = len(queries)
    shifts = [s for s in (1, n // 3, n // 2) if 0 < s < n]
    out = dict(行の合計=len(lines), 問いの数=n, 語板の属性の数=attr.n_attr, 語板の見出しの数=len(attr.by), 棚の語=G.coverage(lines, attr),
               問いの語=G.coverage({i: q["toks"] for i, q in enumerate(queries)}, attr),
               語だけで引く=dict(そのまま=G.reach(queries, lines, voc, 0, k), 属性を入れ替えた=G.reach(queries, lines, swp, 0, k),
                           正解をずらした=[G.reach(queries, lines, voc, s, k) for s in shifts]))
    recs = G.reach(queries, lines, voc, 0, k, detail=True)
    out["問いごと"] = [dict(問ID=q["id"], 分け=[r["cls"] for r in recs if r["id"] == q["id"]], 順位=[r["rank"] for r in recs if r["id"] == q["id"]]) for q in queries]
    ex = [dict(問ID=r["id"], 問いの語="/".join(r["word"]), 分け=r["cls"], 順位=r["rank"], 相方="/".join(r["partner"]) if r["partner"] else None) for r in (recs[i] for i in golden(len(recs), picks))]
    return out, ex


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--q17", required=True)
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--out")
    ap.add_argument("--examples")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--picks", type=int, default=6)
    a = ap.parse_args()
    rows, table = read_lines(a.lines), read_table(a.q17)
    if a.parse:
        print(json.dumps(dict(解析した文=parse(rows, table, a.parse)), ensure_ascii=False))
        return
    lines, queries = load(rows, table, L.read_conllu(a.conllu))
    out, ex = run(lines, queries, AB.AttrBase(json.load(open(a.content, encoding="utf-8"))), a.k, a.picks)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    if a.examples:
        with open(a.examples, "w", encoding="utf-8", newline="\n") as f:
            json.dump(ex, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "問いごと"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
