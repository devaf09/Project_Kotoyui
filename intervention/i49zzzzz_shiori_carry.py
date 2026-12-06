"""栞・向き付き対応の当て v0.1（掲示板 #509、試験側の仮の窓口）。

205 節の C の表（役割の数 v0.1 の state）を凍結したまま、問いの名詞の鍵 → 候補の名詞の鍵 の数を引くだけ。
  問いの名詞と候補の名詞は、同じ原形の時だけ組にする（名前の一覧や役割の変換規則は与えない）。
  鍵は (係り先の原形, 依存ラベル, 付いた助詞)。問いの側の鍵も、解析器の出力のまま使う（「は」を「が」に直さない）。
  発火した対応 = 表で数が 1 以上の (問いの鍵 → 候補の鍵)。出典 = 表の版と指紋、経験の対の数。支持 = その数。
品物の一致は別欄（問いの obj の原形と候補の obj の原形が同じか）。
元の順位（出来事の照合 v0.1 の ① ②）は、そのまま並べて残す。総合点・閾値・選択の規則は持たない。
材料の重なり: C の表の元の対（前・後の文）が与えられた時だけ、候補・問いと同じ文が有るか、同じ動詞の対（問いの動詞 → 候補の動詞）が有るかを記録する。
乱数なし。本体への接続・肯否への変換は無い。
"""
from __future__ import annotations

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_match as M
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_roles as R

VERSION = "栞・向き付き対応の当て v0.1"


def _verbs(table):
    return [r["原形"] for r in E.predicate_rows(table)]


def _obj(table):
    return sorted({r["原形"] for r in table if r["UPOS"] in R.NOUNS and r["依存ラベル"] == "obj"})


def overlap(pairs, question, sources, parse):
    """C の表の元の対に、同じ文・同じ動詞の対が有るか。→ dict(同じ文=[ID], 同じ動詞の対=[ID ごとの真偽])。"""
    qv = set(_verbs(O.word_table(parse(question))))
    texts = {p[s] for p in pairs for s in ("前", "後")}
    out = []
    for s in sources:
        cv = set(_verbs(O.word_table(parse(s["文"]))))
        same_pair = [p["ID"] for p in pairs
                     if qv & set(_verbs(O.word_table(parse(p["前"])))) and cv & set(_verbs(O.word_table(parse(p["後"]))))]
        out.append(dict(ID=s["ID"], 同じ文が表の材料に有る=s["文"] in texts, 同じ動詞の対を持つ材料の対=same_pair))
    return dict(問いと同じ文が表の材料に有る=question in texts, 候補=out)


def carry(state, question, sources, parse, pairs=None):
    """sources = [{ID, 行, 文}]。→ dict(版, 表, 問いの名詞, 元の順位, 候補ごとの対応と品物の一致[, 材料の重なり])。"""
    qt = O.word_table(parse(question))
    qn = {n: k for _, n, k in R.noun_keys(qt)}
    qobj = _obj(qt)
    ranks = M.match(question, [dict(行=s["行"], 文=s["文"]) for s in sources], parse)
    by_line = {m: {r["行"]: (r["点"], r["順位"], r["同点の数"]) for r in ranks["候補"].get(m, {}).get("行", [])} for m in M.MODES}
    src = dict(版=state["版"], 指紋=R.fingerprint(state), 経験の対=state["経験の対"])
    rows = []
    for s in sources:
        ct = O.word_table(parse(s["文"]))
        nouns = []
        for pos, n, k in R.noun_keys(ct):
            q = qn.get(n)
            c = R.support(state, q, k) if q is not None else 0
            nouns.append(dict(位置=pos, 原形=n, 候補の鍵=list(k), 問いの鍵=list(q) if q is not None else None,
                              発火した対応=([list(q), list(k)] if c else None), 出典=(src if c else None), 支持=c))
        cobj = _obj(ct)
        rows.append(dict(ID=s["ID"], 行=s["行"], 元の順位={m: by_line[m].get(s["行"]) for m in M.MODES}, 名詞=nouns,
                         発火した数=sum(x["支持"] > 0 for x in nouns), 品物の一致=bool(qobj) and qobj == cobj, 品物=dict(問い=qobj, 候補=cobj)))
    out = dict(版=VERSION, 表=src, 問いの名詞=[dict(原形=n, 鍵=list(k)) for n, k in qn.items()], 候補=rows, 選択="しない")
    if pairs is not None:
        out["材料の重なり"] = overlap(pairs, question, sources, parse)
    return out
