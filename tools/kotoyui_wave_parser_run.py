"""波の解析 v0.1（intervention/kotoyui_wave_parser.py）を、GiNZA を先生にして覚えさせ、覚えていない文で GiNZA と照らして点を数える。

  python tools/kotoyui_wave_parser_run.py material --doc docs/i49_inner_vessel.md --out 文.txt   文書から文を取り出す（1 行 1 文）
  python tools/kotoyui_wave_parser_run.py run --text 文.txt --out 結果.json [--train N] [--test M]
文の分け方（material）: 文書の行から記号・表・コードの行を除き、「。」で切って、8〜60 文字で、仮名か漢字を含む文を、出た順に重複なく取る。
run: 文を出た順に 5 つずつ区切り、5 番目を試す文、残りを覚える文にする（乱数なし）。覚える文は先頭から N、試す文は先頭から M まで。
  先生 = GiNZA（解析の口 v0.1 の既定の中身）。生徒 = 波の解析 v0.1（切れ目は GiNZA のまま）。
  対照 = 同じ表の形を覚えた中でいちばん多い札を出す（見た事が無い形は NOUN・dep・0）。波を使わない一番素朴な覚え方。
  点は解析の口 v0.1 の score（欄ごとの一致の数、割合は出さない）。結果には候補の数と、出した札が候補の何番目だったかの数も入れる。
本文が入るので、結果と文のファイルはリポジトリの外に置く。
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
import kotoyui_parser as P  # noqa: E402
import kotoyui_wave_parser as WP  # noqa: E402

JA = re.compile(r"[぀-ヿ一-鿿]")
DROP = re.compile(r"[`|#*<>{}\[\]=_/\\]")


def material(lines):
    out, seen = [], set()
    for line in lines:
        line = line.strip()
        if not line or line.startswith(("|", "```", "#")):
            continue
        line = re.sub(r"^[-*0-9.、\s]+", "", line)
        for s in line.split("。"):
            s = s.strip()
            if DROP.search(s) or not (8 <= len(s) <= 60) or not JA.search(s) or s in seen:
                continue
            seen.add(s)
            out.append(s + "。")
    return out


def split(sents):
    return [s for i, s in enumerate(sents) if i % 5 != 4], [s for i, s in enumerate(sents) if i % 5 == 4]


class Baseline:
    def __init__(self):
        self.by = collections.defaultdict(collections.Counter)

    def learn(self, toks):
        for t in toks:
            self.by[t[5]][(t[2], t[4], 0 if t[3] == 0 else t[3] - t[0], WP.lemma_rule(t[5], t[1]))] += 1

    def read(self, forms):
        out = []
        for i, f in enumerate(forms):
            c = self.by.get(f)
            lab = next((lab for lab, _ in c.most_common() if lab[2] == 0 or 0 <= i + lab[2] < len(forms)), None) if c else None
            lab = lab or ("NOUN", "dep", 0, (0, ""))
            out.append((i + 1, WP.apply_rule(f, lab[3]), lab[0], 0 if lab[2] == 0 else i + 1 + lab[2], lab[1], f))
        return out


def run(sents, teacher, n_train, n_test, mode="sum"):
    train, test = split(sents)
    train, test = train[:n_train], test[:n_test]
    gold_train = [teacher(s) for s in train]
    gold_test = [teacher(s) for s in test]
    wp, base = WP.WaveParser(segment=None, mode=mode), Baseline()
    t0 = time.time()
    for g in gold_train:
        wp.learn(g)
        base.learn(g)
    t1 = time.time()
    pairs_w, pairs_b, ranks, ncand = [], [], collections.Counter(), collections.Counter()
    for g in gold_test:
        forms = [t[5] for t in g]
        out, rec = wp.read(forms)
        pairs_w.append((g, out))
        pairs_b.append((g, base.read(forms)))
        for r in rec:
            ranks[r["選んだ順位"]] += 1
            ncand[min(r["候補の数"], WP.TOP)] += 1
    t2 = time.time()
    unseen = sum(1 for g in gold_test for t in g if t[5] not in base.by)
    return dict(版=[WP.VERSION, P.VERSION], 支持の取り方=mode, 文=dict(全部=len(sents), 覚えた=len(train), 試した=len(test)),
                覚えた量=wp.size(), 試した語=sum(len(g) for g in gold_test), 覚えていない形の語=unseen,
                波=P.score(pairs_w), 対照=P.score(pairs_b),
                出した札の順位={str(k): v for k, v in sorted(ranks.items(), key=lambda x: (x[0] is None, x[0] or 0))},
                候補の数={str(k): v for k, v in sorted(ncand.items())}, 秒=dict(覚える=round(t1 - t0, 1), 読む=round(t2 - t1, 1)),
                手で置いた値=dict(D=WP.D, SHIFT=WP.SHIFT, WIN=WP.WIN, TOP=WP.TOP))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("material")
    m.add_argument("--doc", required=True)
    m.add_argument("--out", required=True)
    r = sub.add_parser("run")
    r.add_argument("--text", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--train", type=int, default=600)
    r.add_argument("--test", type=int, default=150)
    r.add_argument("--mode", default="sum", choices=WP.MODES, help="sum = v0.1、nearest = v0.2（376 節）")
    a = ap.parse_args()
    if a.cmd == "material":
        with open(a.doc, encoding="utf-8") as f:
            sents = material(f)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(sents) + "\n")
        res = dict(文=len(sents))
    else:
        with open(a.text, encoding="utf-8") as f:
            sents = [x.strip() for x in f if x.strip()]
        res = run(sents, P.make(log=""), a.train, a.test, a.mode)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    sys.stdout.buffer.write((json.dumps(res, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
