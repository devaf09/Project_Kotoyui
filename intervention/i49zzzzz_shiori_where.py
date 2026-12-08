"""栞・物の場所の読み出し v0.1（掲示板 #573・#574、小さな接続）。

「どこ」を尋ねる問いについて、問いに出た物が、本文のどの述語の行で、どの場所に置かれた・動かされたかを、原文の順に並べる。
決まり（測る前に固定）:
  1. 問いの名詞の句（疑問の語を除く）を「問いの物」とする。名詞は複合で掛かる語を前に付けた句で比べる。
  2. 本文の述語の行のうち、問いの物が名詞として付き、かつ場所の助詞（PLACE）の付いた別の名詞が有る行だけを「場所の行」とする。
     物が付いていない行（別の人だけが動いた行など）は、場所の語が有っても数えない。「物が付かない行」に記録するだけ。
  3. 同じ文の中で、述語 A が述語 B に連用で係り（LINK）、B に目的語の助詞（OBJ）の名詞が無い時は、A の目的語の名詞を B が共有する。
     共有で物が付いた行は「共有」と記す。文をまたいだ共有はしない。
  4. 否定の助動詞の付いた行と、疑問の文の行は、場所の行に数えない（別欄に記録）。
  5. 場所の行が有れば、原文の順で最後の行の場所を答えとし、全部の場所の行を履歴として付ける。無ければ 未確定。
  6. 出典（行・述語の位置・場所の名詞の位置）を必ず返す。
未対応（未検証）: 自動詞と他動詞の区別（共有の決まり 3 は、後ろの述語が人だけの移動でも物を共有してしまう）、
  場所の助詞が人に付く場合（相手の名が場所として出る）、予定・引用・仮定、同じ名の別の物。
段の分け方（#623 の候補 1 の下準備。出力は変えない）: keep = 本文を受けた時に、場所の助詞の名詞を持つ述語の行を保存する（問いを見ない）。
  read = 問いが来た時に、保存した行と問いだけを読む（本文を見ない）。decide = keep → read。
手で置いた値: 場所の助詞 PLACE、目的語の助詞 OBJ、連用の係り方 LINK、場所の表示に足す修飾の助詞 OF。疑問の語は問いの入口の一覧と同じ。
"""
from __future__ import annotations

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_yesno as Y

VERSION = "栞・物の場所の読み出し v0.1"
PLACE = ("に", "へ")
OBJ = ("を",)
LINK = ("advcl", "conj")
OF = ("の",)
WH = ("誰", "どこ", "何", "いつ", "なぜ", "どう", "どれ", "どちら", "どの", "どんな", "いくつ", "いくら", "どなた", "どうして")
NOUNS = ("NOUN", "PROPN")


def shown(table, pos):
    """場所の表示: 「の」で掛かる名詞の句を前に付ける（1 段だけ）。比べる時は使わない。"""
    mods = [r for r in table if r["係り先の位置"] == pos and r["依存ラベル"] == "nmod" and r["UPOS"] in NOUNS
            and any(p in OF for p in r["付いた助詞"])]
    return "".join(Y.phrase(table, r["位置"]) + OF[0] for r in sorted(mods, key=lambda r: r["位置"])) + Y.phrase(table, pos)


def items_of(question, parse):
    """問いの物 = 問いの名詞の句（疑問の語と、複合の前の語を除く）。"""
    table = O.word_table(parse(question))
    return [Y.phrase(table, r["位置"]) for r in table
            if r["UPOS"] in NOUNS and r["原形"] not in WH and r["依存ラベル"] != "compound"]


def rows_of(text, parse):
    """文 → 述語の行に、名詞の句・助詞・共有・否定・疑問を足した形。"""
    table = O.word_table(parse(text))
    base = E.predicate_rows(table)
    out = []
    for v in base:
        nouns = [dict(位置=n["位置"], 句=Y.phrase(table, n["位置"]), 表示=shown(table, n["位置"]), 助詞=n["助詞"], 共有=False)
                 for n in v["名詞"]]
        if not any(p in OBJ for n in nouns for p in n["助詞"]):
            for a in base:
                if a["係り先"]["位置"] == v["位置"] and a["係り先"]["ラベル"] in LINK and a["位置"] != v["位置"]:
                    nouns += [dict(位置=n["位置"], 句=Y.phrase(table, n["位置"]), 表示=shown(table, n["位置"]), 助詞=n["助詞"], 共有=True)
                              for n in a["名詞"] if any(p in OBJ for p in n["助詞"])]
        out.append(dict(位置=v["位置"], 原形=v["原形"], 名詞=nouns,
                        否定=[a["位置"] for a in v["助動詞"] if a["原形"] in Y.NEG], 疑問=Y.is_question(table, v["位置"])))
    return out


def keep(lines, parse, state=None):
    """受けた時の段。lines = [{ID, 文}]（原文の順）→ 保存した行（場所の助詞の名詞を持つ述語の行だけ）。問いは見ない。
    state を与えると、その後ろに足す（元の state は変えない）。各行 = ID・述語の位置・原形・場所・ほかの名詞・否定・疑問。"""
    kept = list(state["行"]) if state else []
    for ln in lines:
        for r in rows_of(ln["文"], parse):
            places = [n for n in r["名詞"] if any(p in PLACE for p in n["助詞"])]
            if not places:
                continue
            kept.append(dict(ID=ln["ID"], 述語の位置=r["位置"], 原形=r["原形"],
                             場所=[dict(位置=p["位置"], 句=p["句"], 表示=p["表示"]) for p in places],
                             ほかの名詞=[dict(位置=n["位置"], 句=n["句"], 共有=n["共有"]) for n in r["名詞"] if n not in places],
                             否定=r["否定"], 疑問=r["疑問"]))
    return dict(版=VERSION, 行=kept)


def read(state, question, parse):
    """問いの段。保存した行（keep の出力）と問いだけを読む。本文は読まない。→ decide と同じ形。"""
    items = items_of(question, parse)
    hist, skipped, no_item = [], [], []
    for k in state["行"]:
        mine = [n for n in k["ほかの名詞"] if n["句"] in items]
        rec = dict(ID=k["ID"], 述語の位置=k["述語の位置"], 原形=k["原形"], 場所=k["場所"], 物=mine)
        if not mine:
            no_item.append(rec)
        elif k["否定"] or k["疑問"]:
            skipped.append(dict(rec, 否定=k["否定"], 疑問=k["疑問"]))
        else:
            hist.append(rec)
    last = hist[-1] if hist else None
    return dict(問い=question, 問いの物=items, 状態="場所あり" if last else "未確定",
                場所=[p["表示"] for p in last["場所"]] if last else [], 出典=[last] if last else [],
                履歴=hist, 数えない行=skipped, 物が付かない行=no_item, 文の種類="未検証")


def decide(lines, question, parse):
    """lines = [{ID, 文}]（原文の順）。→ 状態（場所あり／未確定）と、最後の場所・履歴・出典。
    中身は keep（受けた時）→ read（問いの時）の 2 段。出力は分ける前と同じ。"""
    return read(keep(lines, parse), question, parse)


def run(items, parse):
    """items = [{ID, 行: [{ID, 文}], 問い}]。"""
    out = {it["ID"]: decide(it["行"], it["問い"], parse) for it in items}
    count = {}
    for d in out.values():
        count[d["状態"]] = count.get(d["状態"], 0) + 1
    return dict(版=VERSION, 件=out, 集計=count)
