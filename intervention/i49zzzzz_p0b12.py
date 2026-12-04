"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #246）: 最初に見つけた行から、離れた根拠へ戻れるか（156 節、開発用診断）。

資料は 155 節の 16 行の場面、問い A（根拠 2 行）と問い B（根拠 1 行）、またぐ版と同じ束の版。
検索器は既存の 2 つ（148 節の (ア) S = 行ごとの鍵、(ウ) G = 共通する連続 2 文字の数）を別の列で。
第 1 回: 問いの文で全行を平らに引き、首位の集合を取る。
第 2 回: 第 1 回の各行の本文だけを問いにして、その行を除いた行を平らに引き、首位の集合を取る（第 1 回が集合なら和集合）。
返す行 = 第 1 回 と 第 2 回 の首位の和。比べる物 = 元の問いの上位 2 行（2 位が同点ならその点の行を全部）。
手掛かりの語を選んで渡す事はしない。行 ID・根拠は採点だけが使う。人物を答えたとは数えない。
文は研究担当の物で、リポジトリには入れない（行 ID と数だけ。共有する 2 文字の中身は外の資料にだけ書く）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b11 as B11
from i49zzzzz_p0b4 import C

SEARCHERS = B4.COLS[:2]


def _tops(sc):
    top = max(sc.values())
    return sorted(i for i, v in sc.items() if v == top)


def _ranks(sc):
    return {i: 1 + sum(w > v for w in sc.values()) for i, v in sc.items()}


def _top2(sc):
    order = sorted(sc.values(), reverse=True)
    edge = order[1]
    return sorted(i for i, v in sc.items() if v >= edge)


def _one(col, rows, query, proof, text=False):
    text_of = dict(rows)
    s1 = B4.scores(col, rows, query, None)
    first = _tops(s1)
    second, steps = set(), []
    for f in first:
        rest = [(i, x) for i, x in rows if i != f]
        s2 = B4.scores(col, rest, text_of[f], None)
        t2 = _tops(s2)
        second |= set(t2)
        st = dict(問いにした行=f, 点=s2, 順位=_ranks(s2), 首位=t2, 根拠の順位={p: _ranks(s2)[p] for p in proof if p in s2})
        st["首位と共有する連続2文字の数"] = {t: len(C.grams(text_of[f]) & C.grams(text_of[t])) for t in t2}
        if text:
            st["首位と共有する連続2文字"] = {t: sorted(C.grams(text_of[f]) & C.grams(text_of[t])) for t in t2}
        steps.append(st)
    back = sorted(set(first) | second)
    t2o = _top2(s1)
    res = dict(第1回=dict(点=s1, 順位=_ranks(s1), 首位=first, 根拠の順位={p: _ranks(s1)[p] for p in proof}), 第2回=steps,
               二段=dict(返した行=back, 返した行の数=len(back), 根拠が全部そろった=set(proof) <= set(back), 余分な行=[i for i in back if i not in proof],
                       走査した行の数=len(rows) + (len(rows) - 1) * len(first)),
               元の問いの上位2行=dict(返した行=t2o, 返した行の数=len(t2o), 根拠が全部そろった=set(proof) <= set(t2o), 余分な行=[i for i in t2o if i not in proof],
                               走査した行の数=len(rows)))
    if text:
        res["第1回と根拠が共有する連続2文字"] = {p: sorted(C.grams(query) & C.grams(text_of[p])) for p in proof}
    return res


def measure(scene, text=False):
    ids = sorted(scene["行"])
    out = {}
    for qn, qv in scene["問い"].items():
        vs = {vn: {col: _one(col, [(i, scene["行"][i]) for i in order], qv["文"], qv["根拠"], text) for col in SEARCHERS} for vn, order in B11.versions(ids).items()}
        a, b = vs.values()
        out[qn] = dict(根拠=qv["根拠"], 人物を答えたか="数えない", 二つの版で同じ結果=all(json.dumps(a[c], sort_keys=True) == json.dumps(b[c], sort_keys=True) for c in SEARCHERS), 版=vs)
    return dict(行の数=len(ids), 検索器=list(SEARCHERS), 問い=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8")), text="--text" in sys.argv), ensure_ascii=False, indent=1))
