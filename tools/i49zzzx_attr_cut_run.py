"""I49zzzx: 人の話し合いの場面の切れ目を、語板の属性で直前と直後の窓を比べて拾えるか。読み方は `intervention/i49zzzx_attr_cut.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzx_attr_cut_run.py --dir <対話の csv のフォルダ> --speaker_col 0 --parse <出す conllu>
             発話を GiNZA（ja_ginza）で解析して conllu にする。sent_id は「対話の番号|発話の位置」。conllu は材料と同じ扱い（リポジトリにも外にも出さない）。
  数える:    python tools/i49zzzx_attr_cut_run.py --dir <同じフォルダ> --speaker_col 0 --conllu <上の conllu> --content <content_boards.json> --out <数.json>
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--speaker_col", type=int, required=True)
    ap.add_argument("--tag_col", type=int, default=3)
    ap.add_argument("--text_col", type=int, default=6)
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--out")
    a = ap.parse_args()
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
