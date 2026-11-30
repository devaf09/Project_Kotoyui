"""I49zzzl: 場面の 2 択を、語（見出し語と属性の向き）で選ぶ。読み方は `intervention/i49zzzl_word_scene.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzl_word_scene_run.py --items <表.tsv> --parse <出す conllu>
             表の「文」を 1 行ずつ GiNZA（ja_ginza）で解析して conllu にする。sent_id は「問|役|行」。
  数える:    python tools/i49zzzl_word_scene_run.py --items <表.tsv> --conllu <上の conllu> --out <数.json> [--content <content_boards.json>] [--half 0.5]
             --content を渡さなければ、見出し語だけで数える（属性は全部 0 で同点になる）。
出すのは数だけ。確かめの世界（候補の文を他の問いと入れ替えた表）の数も一緒に出す。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzk_text_scene as K  # noqa: E402
import i49zzzl_word_scene as L  # noqa: E402


def rows(qs):
    for q in qs:
        for i, ln in enumerate(q["履歴"], 1):
            yield L.sent_id(q["問"], "履歴", i), ln["文"]
        for k in ("A", "B"):
            yield L.sent_id(q["問"], "候補" + k, 0), q["候補"][k]["文"]


def parse(qs, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = zip(*rows(qs))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for sid, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {sid}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--out")
    ap.add_argument("--half", type=float, default=L.HALF)
    a = ap.parse_args()
    qs = S.read_items(a.items)
    if a.parse:
        print("語に切った行", parse(qs, a.parse), flush=True)
        return
    sents = L.read_conllu(a.conllu)
    attr_of = None
    if a.content:
        import i49m_attr_base as AB
        attr_of = AB.AttrBase(json.load(open(a.content, encoding="utf-8"))).of

    def world(items):
        moved = {}                                           # 入れ替えた世界では、候補の語を、元の問いの候補から取る
        for q in items:
            for k in ("A", "B"):
                moved[(q["問"], "候補" + k)] = q["候補"][k].get("元", (q["問"], "候補" + k))

        def toks_of(qid, role, row):
            if role != "履歴":
                qid, role = moved[(qid, role)]
            return sents[L.sent_id(qid, role, row)]
        return L.measure(items, toks_of, attr_of, a.half)

    for q in qs:                                             # 候補に、元の居場所の印を付ける（入れ替えても語を追えるように）
        for k in ("A", "B"):
            q["候補"][k] = dict(q["候補"][k], 元=(q["問"], "候補" + k))
    res = dict(表=os.path.basename(a.items), 本番=world(qs), 確かめの世界=world(K.swapped(qs)))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for n in L.NAMES:
        x, y = res["本番"]["読み方"][n], res["確かめの世界"]["読み方"][n]
        print(f"{n}\t{x['当たり']:.3f}\t同点 {x['同点']}\t{x['条件ごと']}\t確かめ {y['当たり']:.3f}", flush=True)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
