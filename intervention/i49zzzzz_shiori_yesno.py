"""栞・肯否の照合 v0.1（掲示板 #561・#563、小さな接続）。

はい／いいえ の型の問いを、本文の述語の行（栞・述語の読み出し v0.1）と照らす。題材ごとの分岐は持たない。
決まり（測る前に固定）:
  1. 問いの述語の行のうち名詞を持つ行について、本文に「同じ原形の述語」で「問いの行の名詞が全部付いている」行が有る時だけ結ぶ。
     名詞は、複合（compound）で掛かる語を前に付けた形で比べる。助詞の違いは見ない。
  2. 本文の行が疑問の文（述語に「か」が付く、または次の文末の記号が疑問符）なら「提案」に記録するだけで、支持には数えない。
  3. 結べた行に否定の助動詞が無ければ 肯定、有れば 否定。結べる行が無ければ 未確定（「していない」とは言わない）。
  4. 出典（行の ID・述語の位置・否定の助動詞の位置）を必ず付ける。
  5. 結べた行が複数で肯否が割れたら、後の行を採り、割れた事を記す。
手で置いた値: 否定の助動詞の原形 NEG、疑問の印 ASK と疑問符 QMARK、文末の記号 STOP。
"""
from __future__ import annotations

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O

VERSION = "栞・肯否の照合 v0.1"
NEG = ("ない", "ぬ")
ASK = ("か",)
QMARK = ("？", "?")
STOP = ("。", "？", "?", "！", "!")


def phrase(table, pos):
    """名詞の位置 → 複合で掛かる語を前に付けた原形。"""
    by = {r["位置"]: r for r in table}
    parts = [r for r in table if r["係り先の位置"] == pos and r["依存ラベル"] == "compound" and r["位置"] != pos]
    return "".join(r["原形"] for r in sorted(parts + [by[pos]], key=lambda r: r["位置"]))


def is_question(table, verb_pos):
    """述語が疑問の文に在るか。"""
    for r in table:
        if r["係り先の位置"] == verb_pos and r["原形"] in ASK and r["UPOS"] != "NOUN":
            return True
    for r in sorted(table, key=lambda r: r["位置"]):
        if r["位置"] > verb_pos and r["原形"] in STOP:
            return r["原形"] in QMARK
    return False


def rows_of(text, parse):
    """文 → 述語の行に、名詞の句・否定・疑問の欄を足した形。"""
    table = O.word_table(parse(text))
    out = []
    for v in E.predicate_rows(table):
        neg = [a for a in v["助動詞"] if a["原形"] in NEG]
        out.append(dict(位置=v["位置"], 原形=v["原形"], 名詞の句=[phrase(table, n["位置"]) for n in v["名詞"]],
                        否定=[dict(位置=a["位置"], 原形=a["原形"]) for a in neg], 疑問=is_question(table, v["位置"])))
    return out


def decide(lines, question, parse):
    """lines = [{ID, 文}]（原文の順）。→ 状態（肯定／否定／未確定）と出典。"""
    q = [r for r in rows_of(question, parse) if r["名詞の句"]]
    hits, proposals = [], []
    for ln in lines:
        for s in rows_of(ln["文"], parse):
            for qr in q:
                if s["原形"] == qr["原形"] and all(n in s["名詞の句"] for n in qr["名詞の句"]):
                    rec = dict(ID=ln["ID"], 述語の位置=s["位置"], 原形=s["原形"], 名詞の句=s["名詞の句"], 否定=s["否定"],
                               問いの述語の位置=qr["位置"])
                    (proposals if s["疑問"] else hits).append(rec)
    if not hits:
        state, used, split = "未確定", [], False
    else:
        pol = ["否定" if h["否定"] else "肯定" for h in hits]
        state, used, split = pol[-1], [hits[-1]], len(set(pol)) > 1
    return dict(問い=question, 問いの述語=[dict(位置=r["位置"], 原形=r["原形"], 名詞の句=r["名詞の句"]) for r in q],
                状態=state, 出典=used, 結べた行=hits, 提案=proposals, 割れ=split)


def run(items, parse):
    """items = [{ID, 行: [{ID, 文}], 問い}]。"""
    out = {it["ID"]: decide(it["行"], it["問い"], parse) for it in items}
    count = {}
    for d in out.values():
        count[d["状態"]] = count.get(d["状態"], 0) + 1
    return dict(版=VERSION, 件=out, 集計=count)
