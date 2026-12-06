"""栞・出来事の照合 v0.1（掲示板 #503、試験側の仮の窓口）。

問いの述語の行（述語の読み出し v0.1）と、本文の各述語の行を照らし、全候補の一致・欠落・同点と原文の位置を残す。
  ① 語の一致: 問いの行の語（動詞の原形と名詞の子の原形）の集合と、候補の行の語の集合を比べる。役割は見ない。
  ② 役割付き: (動詞, 原形) と (依存ラベル, 原形) の組で比べる。助詞は見ない（問いの「は」と本文の「が」は、どちらも nsubj として照らす）。
点 = 一致した数。順位は点の大きい順で、同点は同じ順位。重み・閾値・選択の規則は持たない。欠落があっても順位は付けるが、根拠ありとは数えない（呼ぶ側の読み）。
入力の順番は使わない（行番号は記録だけ）。肯否への変換・本体への接続・波は無い。
"""
from __future__ import annotations

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O

VERSION = "栞・出来事の照合 v0.1"
MODES = ("① 語の一致", "② 役割付き")


def items_of(row, mode):
    if mode == MODES[0]:
        return {row["原形"]} | {n["原形"] for n in row["名詞"]}
    return {("動詞", row["原形"])} | {(n["ラベル"], n["原形"]) for n in row["名詞"]}


def _show(x):
    return list(x) if isinstance(x, tuple) else x


def match(question, sources, parse):
    """sources = [{行, 文}]（入力の順）。→ dict(問いの行, 方式ごとの候補)。問いの行は物を持つ最初の動詞の行（無ければ最初の動詞の行）。"""
    qrows = E.predicate_rows(O.word_table(parse(question)))
    if not qrows:
        return dict(問いの行=None, 候補={})
    q = next((r for r in qrows if any(n["ラベル"] == "obj" for n in r["名詞"])), qrows[0])
    cands = [(s["行"], r) for s in sources for r in E.predicate_rows(O.word_table(parse(s["文"])))]
    out = {}
    for m in MODES:
        want = items_of(q, m)
        rows = []
        for line, r in cands:
            have = items_of(r, m)
            hit, miss = want & have, want - have
            rows.append(dict(行=line, 述語の位置=r["位置"], 述語=r["原形"], 名詞=[(n["位置"], n["原形"], n["ラベル"]) for n in r["名詞"]],
                             一致=sorted(map(_show, hit), key=str), 欠落=sorted(map(_show, miss), key=str), 点=len(hit)))
        pts = [r["点"] for r in rows]
        for r in rows:
            r["順位"] = 1 + sum(p > r["点"] for p in pts)
            r["同点の数"] = pts.count(r["点"])
        out[m] = dict(問いの項目数=len(want), 行=rows)
    return dict(問いの行=dict(位置=q["位置"], 原形=q["原形"], 名詞=[(n["位置"], n["原形"], n["ラベル"], n["助詞"]) for n in q["名詞"]]), 候補=out)
