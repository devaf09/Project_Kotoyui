"""I49zzzt 段 2: 青空文庫から章の分かる本を選び、同じ表記の問いを機械的に作って、平らな検索（比べ役）で引く道具（`intervention/i49zzzt_books.py`）。

本文は外に出さない。--out_dir（PC の中）に書く物:
  books_index.tsv   本・章・行の番号の一覧（本文は無し。掲示板に置いて良い）: 作品ID / 作品名 / 著者 / 章の番号 / 章の題 / 章の最初の行の番号 / 章の行の数
  lines.tsv         本文の行（PC の中だけ。掲示板にもリポジトリにも置かない）: 作品ID / 章の番号 / 行の番号 / 文
  result.json       数だけ（選んだ本の数、行の数、問いの数、検索ごとの当たり・時間・保存量）

python tools/i49zzzt_books_run.py --src <青空文庫の元の txt のフォルダ> --meta <作品の一覧.csv> --out_dir <PC の中の置き場> [--n_books 5] [--queries 300] [--dims 1024 4096]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzt_books as B  # noqa: E402

ID_IN_NAME = re.compile(r"^(\d+)_")


def read_meta(path):
    """作品の一覧 → {作品ID（数）: (作品名, 著者)}。新字新仮名で、著作権フラグの無い作品だけ。"""
    ok = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("文字遣い種別") != "新字新仮名" or r.get("作品著作権フラグ") != "なし" or r.get("人物著作権フラグ", "なし") != "なし":
                continue
            try:
                ok[int(r["作品ID"])] = (r.get("作品名", ""), (r.get("姓", "") + r.get("名", "")))
            except (KeyError, ValueError):
                continue
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--meta", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--n_books", type=int, default=5)
    ap.add_argument("--queries", type=int, default=300)
    ap.add_argument("--dims", type=int, nargs="+", default=[1024, 4096])
    a = ap.parse_args()
    meta = read_meta(a.meta)
    cands, seen, scanned = {}, set(), 0
    for name in sorted(os.listdir(a.src)):
        m = ID_IN_NAME.match(name)
        if not m or not name.endswith(".txt") or int(m.group(1)) not in meta or int(m.group(1)) in seen:
            continue
        scanned += 1
        raw = open(os.path.join(a.src, name), "rb").read()
        if "見出し］".encode("cp932") not in raw and "見出し］".encode("utf-8") not in raw:
            continue
        ch = B.parse_book(B.decode(raw))
        if B.fits(ch):
            seen.add(int(m.group(1)))
            cands[f"{int(m.group(1)):06d}"] = ch
    picked = B.pick_books(list(cands), a.n_books)
    books = {b: cands[b] for b in picked}
    rows = B.flatten(books)
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "books_index.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["作品ID", "作品名", "著者", "章の番号", "章の題", "章の最初の行の番号", "章の行の数"])
        for b in picked:
            k = 0
            for c, (title, lines) in enumerate(books[b]):
                w.writerow([b, *meta[int(b)], c, title, k, len(lines)])
                k += len(lines)
    with open(os.path.join(a.out_dir, "lines.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["作品ID", "章の番号", "行の番号", "文"])
        w.writerows(rows)
    qs = B.make_queries(rows, a.queries)
    res = dict(見た作品=scanned, 候補の本=len(cands), 選んだ本=picked, 章の数={b: len(books[b]) for b in picked}, 行の数={b: sum(len(c[1]) for c in books[b]) for b in picked},
               行の合計=len(rows), 問いの数=len(qs), 問いの帯={nm: sum(q["帯"] == nm for q in qs) for nm, _, _ in B.BANDS}, 検索=[])
    res["検索"].append(B.evaluate(B.FlatCounts(rows), rows, qs))
    for d in a.dims:
        r = B.evaluate(B.FlatWaves(rows, d), rows, qs)
        r["次元"] = d
        res["検索"].append(r)
    json.dump(res, open(os.path.join(a.out_dir, "result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
