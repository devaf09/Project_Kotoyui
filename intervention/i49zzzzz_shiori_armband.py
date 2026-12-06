"""栞・属性の表 v0.1（掲示板 #474 の比較、試験側の仮設）。

本文の語の表から、動詞ごとの行 (主＝nsubj, 物＝obj, 修飾＝物に nmod・の で掛かる名詞, 添え＝動詞に助詞なしで掛かる名詞, 出典) を取り出して保存するだけ。
問いも同じ取り出しを通し、物を持つ最初の動詞の行を型として、既読の範囲の行と照らす。語の一覧・人物名・正解の着用者・選択の規則は持たない。
取り出せない欄は空のまま残す。条件 N は語の表だけを記録し、対応を作らない。
"""
from __future__ import annotations

import i49zzzzz_shiori_observe as O

VERSION = "栞・属性の表 v0.1"
STATES = ("問いから型が出ない", "該当 0", "1 つ", "複数", "時点の欄が空の行だけ")


def _nouns(table, head, dep, particle=None):
    return [r["原形"] for r in table if r["係り先の位置"] == head and r["位置"] != head and r["依存ラベル"] == dep
            and r["UPOS"] in ("NOUN", "PROPN", "PRON") and (particle is None or particle in r["付いた助詞"])]


def rows(table, source=None):
    """語の表 → 動詞ごとの行。"""
    out = []
    for v in table:
        if v["UPOS"] != "VERB":
            continue
        objs = [r for r in table if r["係り先の位置"] == v["位置"] and r["依存ラベル"] == "obj"]
        mods = sorted({m for o in objs for m in _nouns(table, o["位置"], "nmod", "の")})
        bare = [r["原形"] for r in table if r["係り先の位置"] == v["位置"] and r["位置"] != v["位置"] and r["UPOS"] in ("NOUN", "PROPN")
                and not r["付いた助詞"] and r["依存ラベル"] not in ("nsubj", "obj", "compound")]
        out.append(dict(出典=source, 動詞=v["原形"], 主=_nouns(table, v["位置"], "nsubj"), 物=[o["原形"] for o in objs], 修飾=mods, 添え=bare))
    return out


def pattern(question_table):
    """問いの行のうち、物を持つ最初の行を型にする。無ければ None。"""
    for r in rows(question_table):
        if r["物"]:
            return dict(動詞=r["動詞"], 物=r["物"], 修飾=r["修飾"], 添え=r["添え"])
    return None


def lookup(text_rows, pat):
    """型と、動詞・物・修飾が合う行を集め、時点（添え）で分ける。選択はしない。"""
    if pat is None:
        return dict(状態=STATES[0], 合う行=[], 時点が空の行=[], 時点が違う行=[], 主=[], 選択="しない")
    hit, empty, other = [], [], []
    for r in text_rows:
        if r["動詞"] != pat["動詞"] or not set(pat["物"]) & set(r["物"]) or not set(pat["修飾"]) <= set(r["修飾"]):
            continue
        if not pat["添え"]:
            hit.append(r)
        elif not r["添え"]:
            empty.append(r)
        elif set(pat["添え"]) & set(r["添え"]):
            hit.append(r)
        else:
            other.append(r)
    who = sorted({w for r in hit for w in r["主"]})
    st = STATES[4] if not hit and empty else STATES[1] if not who else STATES[2] if len(who) == 1 else STATES[3]
    return dict(状態=st, 合う行=hit, 時点が空の行=empty, 時点が違う行=other, 主=who, 選択="しない")


def run_item(item, parse, cond):
    """1 場面 → 問いごとの記録。既読の数までの文だけを使う。"""
    out = []
    for q in item["問い"]:
        read = item["本文"][: q["既読"]]
        tables = {s["id"]: O.word_table(parse(s["文"])) for s in read}
        rec = dict(場面=item["id"], 問い=q["id"], 条件=cond, 既読=[s["id"] for s in read])
        if cond == "N":
            rec.update(語の表=tables, 結果="未接続")
        else:
            trows = [r for sid, t in tables.items() for r in rows(t, sid)]
            pat = pattern(O.word_table(parse(q["文"])))
            rec.update(表=trows, 型=pat, **lookup(trows, pat))
        out.append(rec)
    return out
