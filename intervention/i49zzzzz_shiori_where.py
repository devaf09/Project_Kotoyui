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
修飾を残す（mark=True の時だけ。既定は False で、出力は変わらない。掲示板 #723 の開発用の比較）:
  物の名詞に連体（ACL）で掛かる述語（動詞）が在れば、その原形を名の後ろに印として付けた鍵で物を持つ（本文も問いも同じ決まり）。
  合う = 名が同じで、印が両方に在る時は印も同じ（片方に印が無ければ合う）。述語の違いは手掛かりで、別の物の確定には使わない。
  受けた時: 印の無い名は、それまでに保存した鍵のうち合う物がちょうど 1 つなら、その鍵にまとめる。0 か 2 つ以上ならそのまま。印の有る名はまとめない。
  問いの時: 問いの物と合う保存の鍵を全部「問いの物」に足して読む。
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
ACL = ("acl",)
MARK_L, MARK_R, MARK_SEP = "〔", "〕", "・"


def mark_of(table, pos):
    """名詞に連体で掛かる動詞の原形（位置の順）。無ければ空。"""
    vs = [r for r in table if r["UPOS"] == "VERB" and r["係り先の位置"] == pos and r["依存ラベル"] in ACL and r["位置"] != pos]
    return MARK_SEP.join(r["原形"] for r in sorted(vs, key=lambda r: r["位置"]))


def key_of(table, pos, mark):
    """物の鍵。mark=False なら句そのまま。"""
    m = mark_of(table, pos) if mark else ""
    return Y.phrase(table, pos) + (MARK_L + m + MARK_R if m else "")


def split_key(key):
    """鍵 → (名, 印)。印が無ければ空。"""
    if key.endswith(MARK_R) and MARK_L in key:
        i = key.rindex(MARK_L)
        return key[:i], key[i + 1:-1]
    return key, ""


def fits(a, b):
    """名が同じで、印が両方に在る時は印も同じ。"""
    (na, ma), (nb, mb) = split_key(a), split_key(b)
    return na == nb and (not ma or not mb or ma == mb)


def shown(table, pos):
    """場所の表示: 「の」で掛かる名詞の句を前に付ける（1 段だけ）。比べる時は使わない。"""
    mods = [r for r in table if r["係り先の位置"] == pos and r["依存ラベル"] == "nmod" and r["UPOS"] in NOUNS
            and any(p in OF for p in r["付いた助詞"])]
    return "".join(Y.phrase(table, r["位置"]) + OF[0] for r in sorted(mods, key=lambda r: r["位置"])) + Y.phrase(table, pos)


ASK_POS = NOUNS   # 問いの物に取る品詞。診断用の切り替え（326 節、研究担当 #781）では NOUNS + ("PRON",) にする。既定は変えない。


def items_of(question, parse, mark=False):
    """問いの物 = 問いの名詞の句（疑問の語と、複合の前の語を除く）。品詞は ASK_POS（既定 NOUN・PROPN）。"""
    table = O.word_table(parse(question))
    return [key_of(table, r["位置"], mark) for r in table
            if r["UPOS"] in ASK_POS and r["原形"] not in WH and r["依存ラベル"] != "compound"]


def rows_of(text, parse, mark=False):
    """文 → 述語の行に、名詞の句・助詞・共有・否定・疑問を足した形。mark=True の時は、句を物の鍵（修飾の印つき）にする。"""
    table = O.word_table(parse(text))
    base = E.predicate_rows(table)
    out = []
    for v in base:
        nouns = [dict(位置=n["位置"], 句=key_of(table, n["位置"], mark), 表示=shown(table, n["位置"]), 助詞=n["助詞"], 共有=False)
                 for n in v["名詞"]]
        if not any(p in OBJ for n in nouns for p in n["助詞"]):
            for a in base:
                if a["係り先"]["位置"] == v["位置"] and a["係り先"]["ラベル"] in LINK and a["位置"] != v["位置"]:
                    nouns += [dict(位置=n["位置"], 句=key_of(table, n["位置"], mark), 表示=shown(table, n["位置"]), 助詞=n["助詞"], 共有=True)
                              for n in a["名詞"] if any(p in OBJ for p in n["助詞"])]
        out.append(dict(位置=v["位置"], 原形=v["原形"], 名詞=nouns,
                        否定=[a["位置"] for a in v["助動詞"] if a["原形"] in Y.NEG], 疑問=Y.is_question(table, v["位置"])))
    return out


def keep(lines, parse, state=None, mark=False):
    """受けた時の段。lines = [{ID, 文}]（原文の順）→ 保存した行（場所の助詞の名詞を持つ述語の行だけ）。問いは見ない。
    state を与えると、その後ろに足す（元の state は変えない）。各行 = ID・述語の位置・原形・場所・ほかの名詞・否定・疑問。"""
    kept = list(state["行"]) if state else []
    for ln in lines:
        for r in rows_of(ln["文"], parse, mark):
            places = [n for n in r["名詞"] if any(p in PLACE for p in n["助詞"])]
            if not places:
                continue
            if mark:                                             # 印の無い名を、合う鍵がちょうど 1 つならそれにまとめる
                known = []
                for k in kept:
                    known += [m["句"] for m in k["ほかの名詞"] if m["句"] not in known]
                for n in r["名詞"]:
                    same = [k for k in known if fits(k, n["句"])]
                    if n not in places and not split_key(n["句"])[1] and n["句"] not in known and len(same) == 1:
                        n["句"] = same[0]
            kept.append(dict(ID=ln["ID"], 述語の位置=r["位置"], 原形=r["原形"],
                             場所=[dict(位置=p["位置"], 句=p["句"], 表示=p["表示"]) for p in places],
                             ほかの名詞=[dict(位置=n["位置"], 句=n["句"], 共有=n["共有"]) for n in r["名詞"] if n not in places],
                             否定=r["否定"], 疑問=r["疑問"]))
    return dict(版=VERSION, 行=kept)


def read(state, question, parse, mark=False, extra=()):
    """問いの段。保存した行（keep の出力）と問いだけを読む。本文は読まない。→ decide と同じ形。
    extra = 問いの物に足す鍵（出来事の控えの経路で、同じ物とつながった鍵。既定は無し）。"""
    items = items_of(question, parse, mark)
    if mark:
        for k in state["行"]:
            items += [n["句"] for n in k["ほかの名詞"] if n["句"] not in items and any(fits(n["句"], it) for it in items)]
    items += [x for x in extra if x not in items]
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
