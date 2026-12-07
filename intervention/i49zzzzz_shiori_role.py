"""栞・担い手の読み出し v0.1（掲示板 #579、本線 Q2: 規則＋出来事から、その時点の担い手を読む。小さな接続）。

「誰の ○○ か」を尋ねる問いについて、問いが指す出来事の行と、○○ を述べる規則の行を、場所の句で結ぶ。
決まり（測る前に固定）:
  1. 問いの中の人の疑問の語（WHO）の係り先を「問いの役」とする（原形で比べる）。役に主語・主題で付く名詞の句を「問いの物」とする。
  2. 問いの中の、役以外の動詞を「問いの出来事」とする（原形と、付いた名詞の表示）。無ければ 未確定。
  3. 本文の述語の行のうち、原形が問いの出来事と同じで、問いの出来事の名詞の表示を全部含み、問いの物が名詞として付き、
     否定でも疑問でもない行を「出来事の行」とする。その行の、場所の助詞（PLACE）の付いた名詞の表示を「出来事の場所」とする。
  4. 本文の語のうち、原形が問いの役と同じで、主語（SUBJ）の名詞を持ち、否定でも疑問でもない語を「規則の行」とする。
     主語の名詞の句 = 担い手。条件 = その語に直接付く主語以外の名詞の表示と、それらの名詞に連体（ACL）で掛かる述語に付く名詞の表示。
  5. 出来事の場所が条件に含まれる規則の行の担い手を集める。担い手がちょうど 1 種なら 担い手あり。0 種・2 種以上は 未確定。
  6. 出典（出来事の行・規則の行・結んだ場所の表示）を必ず返す。
  表示 = 「の」で掛かる名詞を前に付けた句（物の場所の読み出しと同じ）。条件と場所は表示で比べる（同じ名詞でも修飾が違えば別）。
時点について: 出来事の行より後の行は見ない、のではなく、どの行も「後で担い手が変わったか」を調べない。
  過去の時点の担い手が保たれるかどうかを判断した結果ではない（未検証）。
未対応（未検証）: 問いの物が規則の対象の種類に当たるかの照合（していない）、規則の例外・優先、予定・引用・仮定、
  同じ出来事が 2 回ある時の選び分け（全部の場所を使う）、条件が場所以外の時。
手で置いた値: 人の疑問の語 WHO、主語のラベル SUBJ、主題のラベル TOPIC、連体のラベル ACL。場所の助詞と表示は物の場所の読み出しのまま。
"""
from __future__ import annotations

import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_where as W
import i49zzzzz_shiori_yesno as Y

VERSION = "栞・担い手の読み出し v0.1"
WHO = ("誰", "どなた")
SUBJ = ("nsubj",)
TOPIC = ("nsubj", "dislocated")
ACL = ("acl",)
NOUNS = ("NOUN", "PROPN")
HAVE = "担い手あり"
NONE = "未確定"


def ask_of(question, parse):
    """問い → 役（原形）・問いの物・問いの出来事。"""
    table = O.word_table(parse(question))
    by = {r["位置"]: r for r in table}
    who = [r for r in table if r["原形"] in WHO]
    if not who or who[0]["係り先の位置"] not in by:
        return None
    role = by[who[0]["係り先の位置"]]
    things = [Y.phrase(table, r["位置"]) for r in table if r["係り先の位置"] == role["位置"] and r["依存ラベル"] in TOPIC
              and r["UPOS"] in NOUNS and r["原形"] not in WHO]
    events = [dict(位置=v["位置"], 原形=v["原形"], 名詞=[n["表示"] for n in v["名詞"]])
              for v in W.rows_of(question, parse) if v["位置"] != role["位置"]]
    return dict(役=role["原形"], 役の位置=role["位置"], 物=things, 出来事=events)


def rules_of(text, role, parse):
    """文 → 役と同じ原形で主語を持つ語ごとに、担い手と条件。"""
    table = O.word_table(parse(text))
    out = []
    for r in table:
        if r["原形"] != role:
            continue
        kids = [k for k in table if k["係り先の位置"] == r["位置"] and k["UPOS"] in NOUNS and k["位置"] != r["位置"]]
        subj = [k for k in kids if k["依存ラベル"] in SUBJ]
        if not subj:
            continue
        aux = [k for k in table if k["係り先の位置"] == r["位置"] and k["依存ラベル"] == "aux" and k["原形"] in Y.NEG]
        if aux or Y.is_question(table, r["位置"]):
            continue
        cond = [k for k in kids if k not in subj]
        for k in list(cond):
            for v in table:
                if v["係り先の位置"] == k["位置"] and v["依存ラベル"] in ACL:
                    cond += [n for n in table if n["係り先の位置"] == v["位置"] and n["UPOS"] in NOUNS]
        out.append(dict(位置=r["位置"], 担い手=[Y.phrase(table, s["位置"]) for s in subj],
                        条件=[dict(位置=c["位置"], 表示=W.shown(table, c["位置"])) for c in cond]))
    return out


def decide(lines, question, parse):
    """lines = [{ID, 文}]（原文の順）。→ 状態（担い手あり／未確定）と、担い手・出典。"""
    ask = ask_of(question, parse)
    base = dict(問い=question, 問いの読み=ask, 状態=NONE, 担い手=[], 出典=[], 出来事の行=[], 規則の行=[],
                物の種類の照合="していない", 後の変化の確認="していない", 文の種類="未検証")
    if not ask or not ask["出来事"]:
        return dict(base, 理由="問いに人の疑問の語が無い" if not ask else "問いに出来事が無い")
    ev, rules = [], []
    for ln in lines:
        for r in W.rows_of(ln["文"], parse):
            for q in ask["出来事"]:
                if r["原形"] != q["原形"] or r["否定"] or r["疑問"]:
                    continue
                have = [n["表示"] for n in r["名詞"]]
                if all(x in have for x in q["名詞"]) and any(n["句"] in ask["物"] for n in r["名詞"]):
                    ev.append(dict(ID=ln["ID"], 述語の位置=r["位置"], 原形=r["原形"],
                                   場所=[n["表示"] for n in r["名詞"] if any(p in W.PLACE for p in n["助詞"])]))
        rules += [dict(ID=ln["ID"], **x) for x in rules_of(ln["文"], ask["役"], parse)]
    places = [p for e in ev for p in e["場所"]]
    hit = [dict(規則の行=dict(ID=x["ID"], 位置=x["位置"]), 担い手=x["担い手"], 場所=c["表示"])
           for x in rules for c in x["条件"] if c["表示"] in places]
    who = sorted({w for h in hit for w in h["担い手"]})
    base = dict(base, 出来事の行=ev, 規則の行=rules)
    if len(who) == 1:
        return dict(base, 状態=HAVE, 担い手=who, 出典=hit, 理由=None)
    why = ("出来事の行なし" if not ev else "規則の行なし" if not rules else "場所に合う規則なし" if not who else "担い手が複数")
    return dict(base, 出典=hit, 理由=why)


def run(items, parse):
    """items = [{ID, 行: [{ID, 文}], 問い}]。"""
    out = {it["ID"]: decide(it["行"], it["問い"], parse) for it in items}
    count = {}
    for d in out.values():
        count[d["状態"]] = count.get(d["状態"], 0) + 1
    return dict(版=VERSION, 件=out, 集計=count)
