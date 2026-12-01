"""I49zzzt: 研究担当が作った問い（Q17 = 意味だけ近い問い、Q18 = 役の向きが逆の対）を、置いて有る 5 冊の行で測る道具。

問いの表は掲示板の中だけの物（リポジトリに入れない）。本文も出さない。出すのは数と、問いの ID、上位に来た行の番号（作品ID と行の番号）だけ。
  Q17（問ID / 作品ID / 正解行 / 問い）: 問いの文だけで、棚の全部の行から引く。正解の行の順位（1 位・10 位以内・順位の逆数の平均）。
      問いと正解の行の、文字 2 つ組の重なり（問いの組の内、正解の行にも有る割合）で 2 つに分けた数も出す（境は真ん中の値）。
      検索ごとに、上位 3 行の番号を出す（正解の他に妥当な行が無いかを、本文を持つ側が見るため）。
  Q18（対ID / 作品ID / 正解行 / 紛らわしい行 / 型 / 問い）: 正解の行の点が、紛らわしい行の点より上か（上・同点・下）。対の両方の問いで上なら「切り替わった」。
検索: 文字 2 つ組の数え / 同・珍しさの重み / 同じ語の数（文字列探し）/ 行ごとの波 / 語の順の組（隣・行の中の全部。Q18 だけ）。

python tools/i49zzzt_q17_run.py --lines <shelf_books_lines_v1.tsv> --q17 <q17.tsv> --q18 <q18.tsv> --out <result.json> [--dims 1024 4096]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzt_books as B  # noqa: E402
import i49zzzt_order as O  # noqa: E402
from i49zzzt_tree_run import read_lines  # noqa: E402


def read_table(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f, delimiter="\t")]


def rank_of(sc, i):
    """行 i の順位（同点は悪い方に数える）。"""
    return int(np.sum(sc >= sc[i]))


def overlap(q, line):
    a, b = B.grams(q), B.grams(line)
    return sum(1 for k in a if k in b) / max(len(a), 1)


def run_q17(rows, table, dims=(1024, 4096)):
    pos = {(b, k): i for i, (b, _, k, _) in enumerate(rows)}
    qs = [dict(id=r["問ID"], row=pos[(r["作品ID"], int(r["正解行"]))], text=r["問い"]) for r in table]
    for q in qs:
        q["ov"] = overlap(q["text"], rows[q["row"]][3])
    med = float(np.median([q["ov"] for q in qs]))
    idx = [B.FlatCounts(rows), B.FlatIdf(rows), B.FlatWords(rows)] + [B.FlatWaves(rows, d) for d in dims]
    out = dict(問いの数=len(qs), 重なりの真ん中=round(med, 4), 重なり=[round(q["ov"], 3) for q in qs], 検索=[], 問いごと=[dict(問ID=q["id"], 重なり=round(q["ov"], 3), 順位={}, 上位={}) for q in qs])

    def summ(rs):
        return dict(問い=len(rs), 一位=round(sum(r == 1 for r in rs) / max(len(rs), 1), 4), 十位以内=round(sum(r <= 10 for r in rs) / max(len(rs), 1), 4),
                    順位の逆数の平均=round(float(np.mean([1.0 / r for r in rs])), 4) if rs else None, 順位の真ん中=float(np.median(rs)) if rs else None)

    for ix in idx:
        name = ix.name + (f"・{ix.dims} 次元" if hasattr(ix, "dims") else "")
        ranks = []
        for q, rec in zip(qs, out["問いごと"]):
            sc = ix.scores([q["text"]])
            r = rank_of(sc, q["row"])
            ranks.append(r)
            rec["順位"][name] = r
            rec["上位"][name] = [f"{rows[i][0]}:{rows[i][2]}" for i in np.argsort(-sc, kind="stable")[:3].tolist()]
        out["検索"].append(dict(検索=name, 全体=summ(ranks), 重なりが少ない側=summ([r for r, q in zip(ranks, qs) if q["ov"] <= med]), 重なりが多い側=summ([r for r, q in zip(ranks, qs) if q["ov"] > med])))
    return out


def run_q18(rows, table, dims=(1024,)):
    pos = {(b, k): i for i, (b, _, k, _) in enumerate(rows)}
    qs = [dict(pair=r["対ID"], kind=r["型"], t=pos[(r["作品ID"], int(r["正解行"]))], d=pos[(r["作品ID"], int(r["紛らわしい行"]))], text=r["問い"]) for r in table]
    methods = [(ix.name, (lambda ix: lambda t: ix.scores([t]))(ix)) for ix in (B.FlatCounts(rows), B.FlatIdf(rows), B.FlatWords(rows))]
    for d in dims:
        w = B.FlatWaves(rows, d)
        methods.append((f"{w.name}・{d} 次元", (lambda w: lambda t: w.scores([t]))(w)))
        for kind in O.KINDS[1:]:
            ix = O.OrderIndex(rows, d, kind)
            methods.append((f"語の順・{ix.name}", ix.scores_text))
    out = dict(問いの数=len(qs), 対の数=len({q["pair"] for q in qs}), 検索=[], 問いごと=[dict(対ID=q["pair"], 型=q["kind"], 正解=f"{rows[q['t']][0]}:{rows[q['t']][2]}", 結果={}, 正解の順位={}) for q in qs])
    for name, fn in methods:
        res = []
        for q, rec in zip(qs, out["問いごと"]):
            sc = fn(q["text"])
            r = "上" if sc[q["t"]] > sc[q["d"]] else "同点" if sc[q["t"]] == sc[q["d"]] else "下"
            res.append(r)
            rec["結果"][name] = r
            rec["正解の順位"][name] = rank_of(sc, q["t"])
        pairs = {}
        for q, r in zip(qs, res):
            pairs.setdefault(q["pair"], []).append(r)
        kinds = {}
        for q, r in zip(qs, res):
            kinds.setdefault(q["kind"], []).append(r)
        out["検索"].append(dict(検索=name, 上=res.count("上"), 同点=res.count("同点"), 下=res.count("下"), 切り替わった対=sum(all(x == "上" for x in v) for v in pairs.values()),
                              型ごと={k: dict(上=v.count("上"), 同点=v.count("同点"), 下=v.count("下")) for k, v in kinds.items()}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--q17")
    ap.add_argument("--q18")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dims", type=int, nargs="+", default=[1024, 4096])
    a = ap.parse_args()
    rows = read_lines(a.lines)
    res = dict(行の合計=len(rows))
    if a.q17:
        res["Q17"] = run_q17(rows, read_table(a.q17), tuple(a.dims))
    if a.q18:
        res["Q18"] = run_q18(rows, read_table(a.q18), tuple(a.dims[:1]))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
