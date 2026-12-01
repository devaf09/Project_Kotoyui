"""I49zzzy: 状態の言い換えを、語で読めるか。読み方は `intervention/i49zzzy_state_words.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzy_state_words_run.py --state_train <表> [<表> ...] [--add_train <表>] --state_eval <表> [<表> ...] --parse <出す conllu>
             全部の表の文を GiNZA（ja_ginza）で解析して conllu にする。sent_id は「表のファイル名|行の位置」。conllu は材料と同じ扱い（リポジトリにも外にも出さない）。
  数える:    python tools/i49zzzy_state_words_run.py --state_train ... [--add_train ...] --state_eval ... --conllu <上の conllu> [--content <content_boards.json>] --out <数.json>
  語の順と掛かり方で: python tools/i49zzzy_state_words_run.py --order --state_train ... --state_eval ... [--pairs <対象を指定する対の表（対ID / 照会対象 / 文 / 状態）>] --conllu <conllu> --out <数.json> [--reads <読み方> ...]
             読み方は `intervention/i49zzzy_state_order.py`。評価の文と同じ題材の例は学びから抜く。対の表は、対象 + 文を入力にする別の集計。--parse にも --pairs を付けると、対の文も語に切る。
評価の表が 2 つ以上なら、表ごとに数える。出すのは数だけ（文も語も出さない）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzp_state_text as P  # noqa: E402
import i49zzzy_state_words as Y  # noqa: E402


def sid(path, i):
    return f"{os.path.basename(path)}|{i}"


def parse(paths, out):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = [], []
    for p in paths:
        for i, (_, t, _) in enumerate(P.read_train(p)):
            ids.append(sid(p, i))
            texts.append(t)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for s, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {s}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def load(paths, sents):
    rows, toks, missing = [], [], 0
    for p in paths:
        for i, x in enumerate(P.read_train(p)):
            rows.append(x)
            missing += sid(p, i) not in sents
            toks.append(sents.get(sid(p, i), []))
    return rows, toks, missing


def load_full(paths, sents):
    """→ ([dict(題材, 対象, 文, 状態, 語, 対)], conllu に無い文の数)。対象の欄は「対象」か「照会対象」。"""
    import csv
    rows, missing = [], 0
    for p in paths:
        with open(p, encoding="utf-8", newline="") as f:
            for i, r in enumerate(csv.DictReader(f, delimiter="\t")):
                g = lambda k: (r.get(k) or "").strip()
                missing += sid(p, i) not in sents
                rows.append({"題材": g("題材"), "対象": g("対象") or g("照会対象"), "文": g("文"), "状態": g("状態"), "語": sents.get(sid(p, i), []), "対": g("対ID")})
    return rows, missing


def main_order(a):
    import i49zzzy_state_order as O
    sents = O.read_conllu(a.conllu)
    reads = tuple(a.reads) if a.reads else O.READS
    assert all(r in O.READS for r in reads), "知らない読み方が有る"
    tr, m = load_full(a.state_train + ([a.add_train] if a.add_train else []), sents)
    res = dict(学びの表=[os.path.basename(p) for p in a.state_train] + ([os.path.basename(a.add_train)] if a.add_train else []), 学びの例=len(tr), conllu_に無い文=m, 読み方=list(reads), 評価の表ごと={})
    seen = {r["文"] for r in tr}
    for p in a.state_eval:
        ev, m3 = load_full([p], sents)
        res["conllu_に無い文"] += m3
        res["評価の表ごと"][os.path.basename(p)] = dict(評価の文=len(ev), 評価の文が学びに有る=sum(r["文"] in seen for r in ev), 題材が学びに有るか=all(r["題材"] in {x["題材"] for x in tr} for r in ev),
                                                  **O.measure(tr, ev, reads))
    if a.pairs:
        pr, m4 = load_full([a.pairs], sents)
        res["conllu_に無い文"] += m4
        ids = list(dict.fromkeys(r["対"] for r in pr))
        pairs = [(k, *[r for r in pr if r["対"] == k]) for k in ids]
        assert all(len(x) == 3 for x in pairs), "対が 2 文ずつに成っていない"
        res["対象を指定する対"] = dict(表=os.path.basename(a.pairs), 対=len(pairs), 対の中で状態が違うか=all(x[1]["状態"] != x[2]["状態"] for x in pairs), 学びに無い印=sorted({r["状態"] for r in pr} - {r["状態"] for r in tr}),
                                  読み方ごと=O.measure_pairs(tr, pairs, reads))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    slim = json.loads(json.dumps(res, ensure_ascii=False))
    for t in slim["評価の表ごと"].values():
        t.pop("行ごと", None)
    print(json.dumps(slim, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state_train", nargs="+", required=True)
    ap.add_argument("--add_train")
    ap.add_argument("--state_eval", nargs="+", required=True)
    ap.add_argument("--pairs")
    ap.add_argument("--order", action="store_true")
    ap.add_argument("--reads", nargs="+")
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.parse:
        print(json.dumps({"語に切った文": parse(a.state_train + ([a.add_train] if a.add_train else []) + a.state_eval + ([a.pairs] if a.pairs else []), a.parse)}, ensure_ascii=False))
        return
    if a.order:
        return main_order(a)
    sents = Y.read_conllu(a.conllu)
    attr_of = None
    if a.content:
        import i49m_attr_base as AB
        attr_of = AB.AttrBase(json.load(open(a.content, encoding="utf-8"))).of
    tr, tr_t, m1 = load(a.state_train, sents)
    ad, ad_t, m2 = load([a.add_train], sents) if a.add_train else ([], [], 0)
    res = dict(学びの表=[os.path.basename(p) for p in a.state_train], 足す学びの表=os.path.basename(a.add_train) if a.add_train else None, 元の例=len(tr), 足す例=len(ad), conllu_に無い文=m1 + m2, 評価の表ごと={})
    for p in a.state_eval:
        ev, ev_t, m3 = load([p], sents)
        res["conllu_に無い文"] += m3
        res["評価の表ごと"][os.path.basename(p)] = dict(評価の文=len(ev), 評価の文が学びに有る=sum(x[1] in {y[1] for y in tr + ad} for x in ev), 学びに無い印=sorted({x[2] for x in ev} - {x[2] for x in tr}),
                                                  **Y.measure(tr, tr_t, ev, ev_t, attr_of, ad, ad_t))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
