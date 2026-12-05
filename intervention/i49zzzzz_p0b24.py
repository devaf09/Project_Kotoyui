"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #303・#306）: 持ち主の行だけを替えた 3 版で、取得行と、取得行から人が答えられる事を並べる（168 節、開発用診断）。

資料は 155 節の 16 行の場面と 2 行の問い。行 08（持ち主の行）だけを 3 版で替え、問い・行 09・ほかの行は固定する。
  A = 原文のまま、B = 持ち主を入れ替えた版（問いの前提が崩れる）、C = 持ち主が分からない版。
検索器と返し方は 156 節のまま（S = 行ごとの鍵、G = 共通する連続 2 文字の数。二段 = 第 1 回と第 2 回の首位の和、比べる物 = 元の問いの上位 2 行）。
人の欄は、測る前に固定した決まりで取得行から機械的に埋める（08 と 09 が両方あれば版ごとの答え、09 だけなら保留、それ以外は答えられない）。
ことゆいの回答文の入口は無いので、機構の欄は「回答文は未測定」とし、出力は行番号の組だけ。
文は研究担当の物で、リポジトリには入れない（行 ID・版の名札・数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b12 as B12

SEARCHERS = B12.SEARCHERS
PROOF = ["08", "09"]
OWNER_ROW = "08"
VERSIONS = ["A", "B", "C"]
MODES = ["二段", "元の問いの上位2行"]
NOT_MEASURED = "回答文は未測定（出力は行番号の組）"


def human(version, got, answers):
    """取得行から人が答えられる事（測る前に固定した決まり）。answers は版ごとの答えの名札。"""
    got = set(got)
    if set(PROOF) <= got:
        return answers[version]
    if "09" in got:
        return "保留（持ち主の行が無い）"
    return "答えられない（しまった行が無い）"


def rows_of(scene, version):
    """版の行。B・C は行 08 だけを差し替える。"""
    rows = dict(scene["行"])
    if version != "A":
        rows[OWNER_ROW] = scene["版"][version]
    return [(i, rows[i]) for i in sorted(rows)]


def measure(scene):
    q = scene["問い"]
    out = {}
    for v in VERSIONS:
        rows = rows_of(scene, v)
        cols = {}
        for col in SEARCHERS:
            x = B12._one(col, rows, q["文"], PROOF)
            cols[col] = dict(第1回=x["第1回"], 第2回=x["第2回"],
                             **{m: dict(x[m], 人が答えられる事=human(v, x[m]["返した行"], scene["答えの名札"]), ことゆいの答え=NOT_MEASURED) for m in MODES})
        out[v] = dict(変えた行=[] if v == "A" else [OWNER_ROW], 検索器=cols)
    same = all(out[v]["検索器"][c][m]["返した行"] == out["A"]["検索器"][c][m]["返した行"] for v in VERSIONS for c in SEARCHERS for m in MODES)
    return dict(行の数=len(scene["行"]), 根拠=PROOF, 検索器=list(SEARCHERS), 返す行は3版で同じ=same, 版=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
