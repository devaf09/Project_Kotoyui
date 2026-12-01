"""I49zzzx: 人の話し合いの場面の切れ目を、語板の属性で直前と直後の窓を比べて拾えるか。読み方は `intervention/i49zzzx_attr_cut.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzx_attr_cut_run.py --dir <対話の csv のフォルダ> --speaker_col 0 --parse <出す conllu>
             発話を GiNZA（ja_ginza）で解析して conllu にする。sent_id は「対話の番号|発話の位置」。conllu は材料と同じ扱い（リポジトリにも外にも出さない）。
  数える:    python tools/i49zzzx_attr_cut_run.py --dir <同じフォルダ> --speaker_col 0 --conllu <上の conllu> --content <content_boards.json> --out <数.json>
  本の行で:  python tools/i49zzzx_attr_cut_run.py --lines <行の表.tsv> --book <作品ID> --cuts <切れ目の表.tsv> [--cut_col <列の名前>] --conllu <棚の conllu（sent_id = 行|作品ID|行の番号）> --content <content_boards.json> --out <数.json>
             1 冊の行の並びで、人が付けた場面の切れ目（新しい区間の先頭の行の番号）を拾えるか。厳密一致と前後 1 行。先頭の 0 は数えない。
csv の読み方は run96（tools/i49zzzn_real_detour_run.py）と同じ。出すのは数だけ（発話の文・語・話題の印・話し手の名前は出さない）。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzl_word_scene as L  # noqa: E402
import i49zzzx_attr_cut as X  # noqa: E402
from i49zzzn_real_detour_run import read_dialogue  # noqa: E402
from i49zzzw_next_run import read_speakers  # noqa: E402


def sid(d, i):
    return f"{d}|{i}"


def parse(D, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids = [sid(d, i) for d, dlg in enumerate(D) for i in range(len(dlg))]
    texts = [t for dlg in D for _, t in dlg]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {s}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def run(D, SP, toks, attr_of):
    reps, stat = X.utter_reps(D, toks, attr_of)
    return dict(対話の数=len(D), 語=stat, 切れ目=X.boundary(D, SP, reps), 先を予測する二択=X.next_pairs(D, SP, reps))


def read_cuts(path, book, col=None):
    """切れ目の表（タブ区切り、1 行目は見出し）→ (新しい区間の先頭の行の番号の並び, 使った列の名前)。
    列を指定しない時は、その本の行で、全部が整数で、0 から始まって増えていく列の内、最後の値が一番大きい列を使う。本の番号の列が有れば、その本の行だけ読む。"""
    import csv
    with open(path, encoding="utf-8-sig", newline="") as f:
        rs = list(csv.DictReader(f, delimiter="\t"))
    own = [r for r in rs if any(str(v).strip() == str(book) for v in r.values())] or rs
    names = [col] if col else list(own[0].keys())
    found = []
    for c in names:
        try:
            v = [int(str(r[c]).strip()) for r in own]
        except (ValueError, TypeError, KeyError):
            continue
        if v and v[0] == 0 and all(x < y for x, y in zip(v, v[1:])):
            found.append((v[-1], v, c))
    if found:                                                   # 区間の通し番号の列も条件に合うので、最後の値が一番大きい列（行の番号）を採る
        _, v, c = max(found, key=lambda t: t[0])
        return v, c
    raise SystemExit("切れ目の列が見つからない（--cut_col で列の名前を指定する）")


def run_book(texts, toks, starts, attr_of):
    """texts = 行の文、toks = 行ごとの語、starts = 新しい区間の先頭の行の番号（0 始まり、0 を含む）。"""
    tags, k = [], -1
    for i in range(len(texts)):
        k += i in set(starts)
        tags.append(k)
    D = [[(t, x) for t, x in zip(tags, texts)]]
    reps, stat = X.utter_reps(D, [toks], attr_of)
    sizes = [b - a for a, b in zip(starts, list(starts[1:]) + [len(texts)])]
    return dict(行=len(texts), 区間=len(starts), 本文中の切れ目=len(starts) - 1, 区間の長さ=dict(一番短い=min(sizes), 真ん中=float(sorted(sizes)[len(sizes) // 2]), 一番長い=max(sizes)),
                語=stat, 切れ目を選ぶ=X.cut_hits(tags, reps[0]))


def main_book(a):
    from i49zzzt_tree_run import read_lines
    rows = [r for r in read_lines(a.lines) if str(r[0]) == str(a.book)]
    rows.sort(key=lambda r: int(r[2]))
    assert [int(r[2]) for r in rows] == list(range(len(rows))), "行の番号が 0 から続いていない"
    starts, col = read_cuts(a.cuts, a.book, a.cut_col)
    assert starts[-1] < len(rows), "切れ目の番号が行の数を越えている"
    sents = L.read_conllu(a.conllu)
    missing = sum(f"行|{a.book}|{r[2]}" not in sents for r in rows)
    toks = [sents.get(f"行|{a.book}|{r[2]}", []) for r in rows]
    import i49m_attr_base as AB
    attr_of = AB.AttrBase(json.load(open(a.content, encoding="utf-8"))).of
    res = dict(conllu_に無い行=missing, 切れ目の列=col, **run_book([r[3] for r in rows], toks, starts, attr_of))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--lines")
    ap.add_argument("--book")
    ap.add_argument("--cuts")
    ap.add_argument("--cut_col")
    ap.add_argument("--speaker_col", type=int)
    ap.add_argument("--tag_col", type=int, default=3)
    ap.add_argument("--text_col", type=int, default=6)
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.lines:
        return main_book(a)
    files = sorted(glob.glob(os.path.join(a.dir, "*.csv")))
    D = [read_dialogue(f, a.tag_col, a.text_col) for f in files]
    if a.parse:
        print(json.dumps({"語に切った発話": parse(D, a.parse)}, ensure_ascii=False))
        return
    SP = [read_speakers(f, a.speaker_col, a.tag_col, a.text_col) for f in files]
    assert all(len(x) == len(y) for x, y in zip(SP, D)), "話し手の列と発話の数が合わない"
    sents = L.read_conllu(a.conllu)
    missing = sum(sid(d, i) not in sents for d, dlg in enumerate(D) for i in range(len(dlg)))
    toks = [[sents.get(sid(d, i), []) for i in range(len(dlg))] for d, dlg in enumerate(D)]
    import i49m_attr_base as AB
    attr_of = AB.AttrBase(json.load(open(a.content, encoding="utf-8"))).of
    res = dict(対話のファイル=len(files), conllu_に無い発話=missing, **run(D, SP, toks, attr_of))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
