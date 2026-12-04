"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #276）: 未見の出来事を予測するための過去の事例の検索で、関係が同じ事例と語が似るだけの事例のどちらが先に返るか（164 節）。

資料: 未知の道具の状態と操作を書いた短い事例（元版と、関係だけを変えた対照版）、問い 1 つ、過去の事例 2 つ（見た目も呼び名も違うが同じ関係の事例と、語が似るが仕組みが違う事例）。
検索文 = 未知の事例の本文と問い。候補 = 過去の事例 2 つだけ。既存の S・G で、版ごとに各事例の点・順位の範囲・首位の同点を書く。
正解の関係・候補の答え・未知の事例の結果は検索器に渡さない。類推そのものを自動で行う実験ではなく、推測に使える事例が返るかを見る。
単独選択の目安は 1/2。対照版は独立な問いとして数えない。文は外の物で、リポジトリには入れない（事例 ID と数だけ）。乱数なし。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12
import i49zzzzz_p0b13 as B13

SEARCHERS = B12.SEARCHERS


def rank_cases(cases, query):
    rows = sorted(cases.items())
    out = {}
    for col in SEARCHERS:
        sc = B4.scores(col, rows, query, None)
        tops = B12._tops(sc)
        out[col] = dict(首位=tops, 首位が同点=len(tops) > 1,
                        事例={i: dict(点=round(float(sc[i]), 4), 順位の範囲=B13._range(sc, i)) for i, _ in rows})
    return out


def run(scene):
    return {v: rank_cases(scene["過去の事例"], text + scene["問い"]) for v, text in scene["未知の事例"].items()}


if __name__ == "__main__":
    import sys
    s = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(dict(検索器=list(SEARCHERS), 版=run(s)), ensure_ascii=False, indent=1))
