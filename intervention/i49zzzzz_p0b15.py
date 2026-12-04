"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #258）: 未知の道具の場面で、問いに要る関係が検索で残ったかを盲検で点検する（159 節、新しい部品は無し）。

資料: claude-cloud が書いた 16 行の場面（架空の道具名）。問いは用途を聞く物と、本文に無い属性を聞く物の 2 つ。
場面・問い・許す意味・根拠・採点者の別解・検索の条件は、測る前に外のファイルに封じ、そのハッシュを先に記録した。
検索は既存の物だけ: S と G、読み方は平らな上位 2 行（`i49zzzzz_p0b12._top2`）と二段（`i49zzzzz_p0b12._one`）。
出力は方式名を伏せた札で出す（札の対応は封じたファイルにだけ有る）。完全に同じ出力はまとめる。機械の出力は行の集合まで。
文は外の物で、リポジトリには入れない（行 ID と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12


def outputs(rows_by_id, question, tags):
    """tags: {札: (検索器, 読み方)}。読み方は "上位2行" か "二段"。→ {札: 返した行の ID の並び}。"""
    rows = [(i, rows_by_id[i]) for i in sorted(rows_by_id)]
    out = {}
    for tag, (col, how) in tags.items():
        if how == "上位2行":
            out[tag] = B12._top2(B4.scores(col, rows, question, None))
        else:
            out[tag] = B12._one(col, rows, question, [])["二段"]["返した行"]
    return out


def merge_same(out):
    """完全に同じ出力をまとめる。→ [(札の並び, 行の並び)]（初めに出た札の順）。"""
    groups = []
    for tag, ids in out.items():
        for g in groups:
            if g[1] == ids:
                g[0].append(tag)
                break
        else:
            groups.append(([tag], ids))
    return groups


TAGS = {"A": (B4.COLS[0], "上位2行"), "B": (B4.COLS[1], "上位2行"), "C": (B4.COLS[0], "二段"), "D": (B4.COLS[1], "二段")}


def measure(sealed):
    res = {}
    for qn, q in sealed["問い"].items():
        out = outputs(sealed["行"], q["文"], TAGS)
        res[qn] = dict(札ごと=out, まとめ=[dict(札=t, 行=i) for t, i in merge_same(out)])
    return res


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
