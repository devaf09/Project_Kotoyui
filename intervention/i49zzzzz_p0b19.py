"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #271）: 似て非なる答えの対で、目的と結果を問う二問に平らな上位 3 行が何を返すか（163 節）。

資料: 161 節の版 A（元版）と、効果の行 06 だけを不成功の文に替えた版（不成功版）の 1 対。問いは目的と結果の 2 つで、別々に引く。
S・G それぞれ平らな上位 3 行（方式の間で同じ予算）。境目の同点は「確実に入る行」と「入り得る行」を両方残し、同点全部を 3 行の成績に換えない。
取得集合は元の行順で返す。根拠の行の固定一致（確実／入り得る／無し）は機械で数え、人の意味の判定は別欄（ここでは作らない）。
機械は行を返すところまでで、目的や結果を解釈したとは数えない。文は外の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12
import i49zzzzz_p0b16 as B16

SEARCHERS = B12.SEARCHERS
BUDGET = 3


def where(i, sure, maybe):
    return "確実" if i in sure else ("入り得る" if i in maybe else "無し")


def one(rows, order, question, watch):
    out = {}
    for col in SEARCHERS:
        sc = B4.scores(col, rows, question, None)
        t = B16.top_n(sc, BUDGET)
        sure = [i for i in order if i in t["確実に入る行"]]
        full = t["境目の同点の件数"] == t["境目から入る数"]
        maybe = [] if full else [i for i in order if i in t["境目の同点の行"]]
        if full:
            sure = [i for i in order if i in set(sure) | set(t["境目の同点の行"])]
        out[col] = dict(確実に入る行=sure, 入り得る行=maybe, 入り得る行から入る数=0 if full else t["境目から入る数"],
                        根拠の行=({i: where(i, sure, maybe) for i in watch}))
    return out


def run(scene):
    res = {}
    for v, rows_by_id in scene["版"].items():
        order = scene["順"]
        rows = [(i, rows_by_id[i]) for i in order]
        res[v] = {qn: one(rows, order, q["文"], q["見る行"]) for qn, q in scene["問い"].items()}
    return res


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(dict(検索器=list(SEARCHERS), 予算=BUDGET, 版=run(s)), ensure_ascii=False, indent=1))
