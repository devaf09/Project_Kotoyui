"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #319）: 170 節の原文と名の交換で、1 つ目の節の接続の言い方だけを替えた対照（171 節、外側の診断。この題材の語形の追試の区切り）。

170 節の部品（`i49zzzzz_p0b26`）と読み取りの決まりをそのまま使い、文だけを替える。節の順・照会候補・問いの述語は固定。
加えて、文ごとに、問いの述語の見出し語を持つ語が解析で節の頭として残ったか（掛かり方と、111 節の決まりで節の頭に成るか）を記録する。
解析器・本体・111 節の規則には手を加えない。文は研究担当の物で、リポジトリには入れない（名札と数だけ）。乱数なし。
"""
from __future__ import annotations

import json

import i49zzzz_target_verb as T
import i49zzzzz_p0b26 as B26


def pred_kept(toks, lemma):
    """問いの述語の見出し語を持つ語 → [dict(掛かり方, 節の頭か)]。"""
    return [dict(掛かり方=t[4], 節の頭か=T.is_head(t)) for t in toks if t[1] == lemma]


def measure(toks_by_sid, cands, pred_lemma, answers):
    m = B26.measure(toks_by_sid, cands, pred_lemma, answers)
    for sid, toks in toks_by_sid.items():
        m["文"][sid]["問いの述語の語"] = pred_kept(toks, pred_lemma)
    return m


if __name__ == "__main__":
    import sys
    mat = json.load(open(sys.argv[1], encoding="utf-8"))
    if "--parse" in sys.argv:
        import spacy
        open(sys.argv[2], "w", encoding="utf-8").write(B26.to_conllu(spacy.load("ja_ginza"), mat["文"]))
    else:
        print(json.dumps(measure(T.read_conllu(sys.argv[2]), mat["候補"], mat["問いの述語"], mat["正答"]), ensure_ascii=False, indent=1))
