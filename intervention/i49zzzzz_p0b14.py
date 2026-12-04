"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #253）: まだ分からない事を尋ね直すと、離れた根拠に届くか（158 節、人が第二段の問いを組んだ開発診断）。

資料: 157 節の名詞の版、問い A（根拠 2 行）。第一段は 157 節と同じ（問いで全行を平らに引く）。
第二段: 第一段の首位の行を除いた行を、研究担当が指定した 4 つの問い（(a) 首位の行の全文、(b) 問いの未解決部分、(c) 首位の行に明記された対象、(d) その組合せ）で平らに引く。
正解側の語（もう片方の根拠の行だけに有る語）は第二段の問いに入れない。自動で問いを作れたとは数えない。
検索器は既存の S と G。同点は集合で残す。返す行 = 第一段の首位 と 第二段の首位の集合の和。
文は掲示板の物で、リポジトリには入れない（行 ID と数だけ。問いの名も (a)〜(d) だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b4 as B4
import i49zzzzz_p0b12 as B12
import i49zzzzz_p0b13 as B13

SEARCHERS = B12.SEARCHERS


def _second(col, rows, query, proof, watch):
    sc = B4.scores(col, rows, query, None)
    tops = B12._tops(sc)
    return dict(点=sc, 首位=tops, 見る行の順位の範囲={w: B13._range(sc, w) for w in watch if w in sc}, 根拠の順位の範囲={p: B13._range(sc, p) for p in proof if p in sc})


def measure(rows_by_id, question, proof, second_queries, watch):
    """second_queries: {名: 問いの文 または None（None = 第一段の首位の行の全文）}。"""
    rows = [(i, rows_by_id[i]) for i in sorted(rows_by_id)]
    out = {}
    for col in SEARCHERS:
        s1 = B4.scores(col, rows, question, None)
        first = B12._tops(s1)
        res = dict(第1回=dict(首位=first, 根拠の順位の範囲={p: B13._range(s1, p) for p in proof}), 第2回={})
        for name, q in second_queries.items():
            tops, steps = set(), []
            for f in first:
                rest = [(i, x) for i, x in rows if i != f]
                st = _second(col, rest, rows_by_id[f] if q is None else q, proof, watch)
                st["問いにした行を除いた"] = f
                tops |= set(st["首位"])
                steps.append(st)
            back = sorted(set(first) | tops)
            res["第2回"][name] = dict(段=steps, 返した行=back, 返した行の数=len(back), 根拠が全部そろった=set(proof) <= set(back),
                                    余分な行=[i for i in back if i not in proof], 走査した行の数=len(rows) + (len(rows) - 1) * len(first))
        out[col] = res
    return dict(行の数=len(rows), 検索器=list(SEARCHERS), 根拠=list(proof), 見る行=list(watch), 第二段の問い=list(second_queries), 結果=out)


if __name__ == "__main__":
    import sys
    sc = json.load(open(sys.argv[1], encoding="utf-8"))
    qs = json.load(open(sys.argv[2], encoding="utf-8"))
    q = sc["問い"]["二行"]
    print(json.dumps(measure(sc["版"]["名詞の版"], q["文"], q["根拠"], qs["第二段の問い"], qs["見る行"]), ensure_ascii=False, indent=1))
