"""語の役の板 v0.1 を、会話文の集まりから数えて作る（完成の道。docs/completion_track.md の 3 節）。

  python tools/kotoyui_role_board_build.py count --input <会話文.json> --out <数え.json.gz> [--procs 4] [--limit N] [--step K]
  python tools/kotoyui_role_board_build.py board --counts <数え.json.gz> --out <板.json.gz> [--min 5]
入力（count）: 青空文庫の会話文の控え（非公開の置き場の data/cache/dialogue_all.json）の形 = [{id, author, runs: [[{u: 発話}, ...], ...]}, ...]。
  1 行 1 発話のテキスト（.txt）も読める。
数える物: 発話を解析の口（GiNZA）に掛け、名詞（NOUN・PROPN・PRON）ごとに、席（助詞と掛かる先の語の組）を数える。
出力（count）: {版, 発話の数, 名詞: {見出し語: {席の鍵: 回数}}}。--min 回に足りない名詞は書かない（種の語は全部書く）。
出力（board）: intervention/kotoyui_role_board.build の板。
元の文は出力に入れない（数だけ）。乱数なし。並べ方は入力の順。--step K は K 個に 1 個だけ使う（下見用）。
途中で止まっても、同じ引数でもう一度回せば続きから数える（<数え>.part に、20 束ごとの途中の数えを置く。終われば消す）。
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import pickle
import sys
import time
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))

_NLP = None


def _init():
    global _NLP
    import spacy
    _NLP = spacy.load("ja_ginza")


def _toks(doc):
    """解析の口（kotoyui_parser の GiNZA）と同じ 6 つの欄。"""
    out = []
    for i, t in enumerate(doc, 1):
        head = 0 if t.head.i == t.i else t.head.i + 1
        out.append((i, t.lemma_, t.pos_, head, t.dep_, t.text))
    return out


def _work(chunk):
    import kotoyui_role_board as RB
    c = Counter()
    for doc in _NLP.pipe(chunk, batch_size=128):
        for _, lemma, _, seat in RB.seats(_toks(doc)):
            c[(lemma, RB.seat_key(seat))] += 1
    return c


def load_utts(path):
    if path.endswith(".txt"):
        with open(path, encoding="utf-8") as f:
            return [ln.strip() for ln in f if ln.strip()]
    with open(path, encoding="utf-8") as f:
        works = json.load(f)
    return [x["u"] for w in works for run in w["runs"] for x in run]


def cmd_count(a):
    import kotoyui_role_board as RB
    utts = load_utts(a.input)[::a.step]
    if a.limit:
        utts = utts[:a.limit]
    utts = [u for u in utts if 1 < len(u) <= 200]
    chunks = [utts[i:i + 2000] for i in range(0, len(utts), 2000)]
    total, t0, done, part = Counter(), time.time(), 0, a.out + ".part"
    if os.path.exists(part):                                     # 途中で止まった時の続き（束の番号と、そこまでの数え）
        with open(part, "rb") as f:
            done, total = pickle.load(f)
        print(f"続きから: {done}/{len(chunks)} 束", flush=True)
    with Pool(a.procs, initializer=_init) as pool:
        for k, c in enumerate(pool.imap(_work, chunks[done:]), done + 1):
            total.update(c)
            if k % 20 == 0 or k == len(chunks):
                with open(part + ".tmp", "wb") as f:
                    pickle.dump((k, total), f)
                os.replace(part + ".tmp", part)
                print(f"{k}/{len(chunks)} 束 {round(time.time() - t0)} 秒 組 {len(total)}", flush=True)
    nouns = {}
    for (lemma, seat), n in total.items():
        nouns.setdefault(lemma, {})[seat] = n
    kept = {w: tab for w, tab in nouns.items() if w in RB.SEED_ROLE or sum(tab.values()) >= a.min}
    out = dict(版=RB.VERSION, 発話の数=len(utts), 名詞の数=len(kept), 名詞=kept)
    with gzip.open(a.out, "wb") as f:
        f.write(json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    if os.path.exists(part):
        os.remove(part)
    print(json.dumps(dict(発話の数=len(utts), 名詞の数=len(kept), 秒=round(time.time() - t0)), ensure_ascii=False))


def cmd_board(a):
    import kotoyui_role_board as RB
    with gzip.open(a.counts, "rb") as f:
        counts = json.loads(f.read().decode("utf-8"))
    board = RB.build(counts["名詞"])
    board["元"] = dict(発話の数=counts["発話の数"], 材料=a.source)
    RB.save(board, a.out)
    print(json.dumps(dict(席の数=len(board["席"]), 名詞の数=len(board["名詞"]), 種の回数=dict(zip(board["役"], board["種の回数"]))), ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("count")
    c.add_argument("--input", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--procs", type=int, default=4)
    c.add_argument("--limit", type=int)
    c.add_argument("--step", type=int, default=1)
    c.add_argument("--min", type=int, default=5)
    c.set_defaults(fn=cmd_count)
    b = sub.add_parser("board")
    b.add_argument("--counts", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--source", default="青空文庫の会話文（著作権の切れた作品）")
    b.set_defaults(fn=cmd_board)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
