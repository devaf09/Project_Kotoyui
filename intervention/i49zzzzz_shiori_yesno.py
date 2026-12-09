"""栞・肯否の照合 v0.2（掲示板 #561・#563・#565、小さな接続）。

はい／いいえ の型の問いを、本文の述語の行（栞・述語の読み出し v0.1）と照らす。題材ごとの分岐は持たない。
決まり（測る前に固定）:
  1. 問いの述語の行のうち名詞を持つ行について、本文に「同じ原形の述語」で「問いの行の名詞が全部付いている」行が有る時だけ結ぶ。
     名詞は、複合（compound）で掛かる語を前に付けた形で比べる。助詞の違いは見ない。
  2. 本文の行が疑問の文（述語に「か」が付く、または次の文末の記号が疑問符）なら「提案」に記録するだけで、支持には数えない。
  3. 結べた行に否定の助動詞が無ければ 肯定、有れば 否定。結べる行が無ければ 未確定（「していない」とは言わない）。
  4. 出典（行の ID・述語の位置・否定の助動詞の位置）を必ず付ける。
  5. 問いの述語の行に主語（nsubj）が明記されている時は、本文の行でも同じ句が主語である時だけ結ぶ。
     主語が別の句・主語が無い行は「別の行為者」に記録するだけで、支持にも否定にも数えない（v0.2、#565 ①）。
  6. 結べた行が複数で肯否が割れたら、後の行を採らず、全部の出典を付けて 未確定 にする（v0.2、#565 ②）。
     同じ対象・同じ時点の訂正かどうかを見分ける段は無い。
未対応（未検証）: 予定・引用・仮定・受け身・回想などの文の種類は見分けない。
手で置いた値: 否定の助動詞の原形 NEG、疑問の印 ASK と疑問符 QMARK、文末の記号 STOP。
"""
from __future__ import annotations

import i49zzzzz_probe as P
import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O

VERSION = "栞・肯否の照合 v0.2"
SUBJ = ("nsubj",)
NEG = ("ない", "ぬ")
ASK = ("か",)
QMARK = ("？", "?")
STOP = ("。", "？", "?", "！", "!")
PT_MATCH, PT_ASKED, PT_GAP = "肯否.結び", "肯否.本文の疑問", "肯否.名詞の欠け"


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
                        主語の句=[phrase(table, n["位置"]) for n in v["名詞"] if n["ラベル"] in SUBJ],
                        否定=[dict(位置=a["位置"], 原形=a["原形"]) for a in neg], 疑問=is_question(table, v["位置"])))
    return out


def decide(lines, question, parse):
    """lines = [{ID, 文}]（原文の順）。→ 状態（肯定／否定／未確定）と出典。"""
    q = [r for r in rows_of(question, parse) if r["名詞の句"]]
    hits, proposals, others = [], [], []
    same, asked, preds, gap, seen = 0, 0, 0, None, set()          # 覗き口のための数え（出力には入れない）
    for ln in lines:
        for s in rows_of(ln["文"], parse):
            preds, asked = preds + 1, asked + bool(s["疑問"])
            same += any(s["原形"] == qr["原形"] for qr in q)
            seen.update(s["名詞の句"])
            for qr in q:
                rest = [n for n in qr["名詞の句"] if n not in qr["主語の句"]]
                miss = [n for n in rest if n not in s["名詞の句"]]
                if s["原形"] == qr["原形"] and miss and (gap is None or len(miss) < len(gap[0])):
                    gap = (miss, len(rest), len(s["名詞の句"]))       # 同じ原形の述語のうち、欠けがいちばん少ない行
                if s["原形"] != qr["原形"] or not all(n in s["名詞の句"] for n in rest):
                    continue
                rec = dict(ID=ln["ID"], 述語の位置=s["位置"], 原形=s["原形"], 名詞の句=s["名詞の句"], 主語の句=s["主語の句"],
                           否定=s["否定"], 問いの述語の位置=qr["位置"])
                if s["疑問"]:
                    proposals.append(rec)
                elif all(n in s["主語の句"] for n in qr["主語の句"]):
                    hits.append(rec)
                else:
                    others.append(rec)
    pol = sorted({"否定" if h["否定"] else "肯定" for h in hits})
    split = len(pol) > 1
    state = pol[0] if len(pol) == 1 else "未確定"
    P.mark(PT_MATCH, "問いに名詞の付く述語が無い" if not q else "結べた: " + ("割れ" if split else state) if hits else "提案だけ" if proposals
           else "別の行為者だけ" if others else "同じ原形の述語は有るが名詞が合わない" if same else "同じ原形の述語が本文に無い",
           本文の述語=preds, 同じ原形の述語=same, 提案=len(proposals), 別の行為者=len(others), 問いの述語の数=len(q))
    if q and not hits and not proposals and not others and gap:  # 「名詞が合わない」の時だけ: いちばん近い行で、問いの名詞が幾つ欠けたか
        miss, need, have = gap
        there = sum(n in seen for n in miss)
        P.mark(PT_GAP, ("欠け 1" if len(miss) == 1 else "欠け 2 以上") + ("（問いの名詞はそれだけ）" if len(miss) == need else "（ほかの名詞は合った）") + " / "
               + ("欠けた名詞は本文の別の述語に在る" if there == len(miss) else "欠けた名詞は本文の述語に付いていない" if not there else "欠けた名詞の一部だけ本文に在る"),
               欠け=len(miss), 問いの名詞=need, その行の名詞=have, 本文に在る欠け=there)
    P.mark(PT_ASKED, "疑問の述語が本文に有る" if asked else "疑問の述語が本文に無い", 疑問の述語=asked, 本文の述語=preds)
    return dict(問い=question,
                問いの述語=[dict(位置=r["位置"], 原形=r["原形"], 名詞の句=r["名詞の句"], 主語の句=r["主語の句"]) for r in q],
                状態=state, 出典=hits, 提案=proposals, 別の行為者=others, 割れ=split, 文の種類="未検証")


def run(items, parse):
    """items = [{ID, 行: [{ID, 文}], 問い}]。"""
    out = {it["ID"]: decide(it["行"], it["問い"], parse) for it in items}
    count = {}
    for d in out.values():
        count[d["状態"]] = count.get(d["状態"], 0) + 1
    return dict(版=VERSION, 件=out, 集計=count)
