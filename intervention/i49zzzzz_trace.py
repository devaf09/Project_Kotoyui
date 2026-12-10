"""読み落としの追跡 v0.1（研究担当 #692 の依頼。覗き口 v0.1 の点を 3 つ足す。計装だけ）。

ねらい: 1 つの報告が「文にはあった → 述語に付いた → 場所の候補に残った → 回答の根拠に使われた」のどこまで通ったかを、同じ行 ID と候補 ID で追う。
足した点（置いた所は 出どころで数える思考の波 receive・explain_later と、問いの入口 ask）:
  波.読み   物と場所の組を作る直前。印 = 組が出来たか、出来なければ実際に分かる最初の欠け。
            値 = 行・文中の名詞（位置・係り先・役割・助詞・掛かる語を含めた範囲）・述語ごとの付いた名詞（位置・役割・助詞・共有・句の範囲）・採った場所（位置・句の範囲・表示の範囲・表示）。
  波.保存   受けた直後。刻みごとに 1 つ。印 = 経路（保存 / 既出 / 更新（取り下げ）/ 数えない / 候補を作れず時間だけ進行）。値 = 行・候補 ID・した事・（時間だけの時）最初の欠け。
  入口.照会 問いを読む時。印 = 対象が読めない / 合う候補なし / 候補は在るが保留 / 根拠あり。値 = 問いの物（位置・句の範囲・対象の印）・保存した行ごとの照合（一致・部分一致・不一致）と候補 ID・波の候補（候補 ID・支持・票の行）・根拠の行。
決まり:
  - 見るだけ。部品の出力・状態・順序を変えない。集めていない時は何もしない（解析も呼ばない）。
  - 正しい物・正しい場所は教えない。部品が実際に読んだ物だけを写す。文の意味が分からなかった理由は推定しない（欠けは、部品の決まりで最初に外れた所の名）。
  - 候補 ID = 「物の印@場所の印」。印 = 句の文字列の SHA-1 の先頭 6 桁（題材の語を出さずに、同じ物・同じ表示を段をまたいで結ぶ為）。
    同じ場所が別の表示で割れると、物の印が同じで場所の印が違う候補に成る。保存されなかった報告は「波.保存」に 保存 が無い。
  - 違和感の値と再読は、今の経路に無い（未接続）。印の値に「読み」= 初読、「違和感」「再読」= 未接続 と書くだけ。
  - 印の名（点・印）は決まった文字列で、題材の語を入れない。題材の語（句・表示）は値の側だけ。
追う: follow(印の並び, 行) → その行が通った段と、最初に落ちた段（語を含まない）。split(印の並び) → 日・一問ごとに分ける（行の番号は日ごとに振り直される為）。
v0.2（275 節。最初の確認で見つけた道具の不具合 2 つの直しと、値の足し 1 つ。印の名と数は v0.1 と同じ）:
  - 波.読み の述語ごとの値に、述語の係り先（位置・役割）を足す。述語が名詞に掛かる形（連体）かどうかを位置で見られるようにする。
  - follow: 「述語に付いた」の段は、場所として採った物でない名詞（話者自身を除く）が述語に付いたかで見る（v0.1 は名詞が 1 つでも付けば通した）。
  - follow: 後の行に票を取り下げられた時は「取り下げた行」に出す（v0.1 は出なかった）。最初に落ちた段の名は変えない。
v0.3（277 節。研究担当 #700 (a) の診断。見るだけで、票・回答・経験は変えない）:
  - 点「波.仮候補」を足す（行ごとに 1 つ、波.読み のすぐ後）。場所の名詞を持つ述語が名詞に連体（ACL）で掛かる時、掛かる先の名詞を「仮候補」として記録する。
    印 = 形が発動しない / 発動: 現行の組あり / 発動: 現行の組なし。値 = 行、仮候補ごとの 述語の位置・掛かる先の名詞の位置・その名詞の役割と助詞・句の範囲・句（題材の語）・
    その述語で現行の読みが作った組の数。仮候補が正しい物かどうかは道具は判断しない（照合は出力を固定した後、道具の外で行う）。
  - 波.読み の印・値、波.保存、入口.照会、follow は v0.2 のまま。
手で置いた値（v0.3 で足した物）: 連体の係り方 ACL。
v0.4（279 節。研究担当 #700 (b) の下調べ。見るだけで、票・回答・経験は変えない）:
  - 波.読み の「採った場所」に「連なり」を足す。場所の名詞から「の」で掛かる名詞を上へ辿り切った並び（外側 → 場所の名詞。句ごと。表示は 1 段だけだが、連なりは全部）。
    値は句（題材の語）と、その印の並び（連なりの印）。
  - place_pairs(印の並び): 1 つの区切りの中で、同じ物の印を持つ組どうしの場所を、連なりで比べる（語を含まない）。関係 = 同じ / 前を含む（一方の連なりが他方の先頭に丸ごと在る。
    後ろに語が足された、より細かい場所）/ 後ろを含む（一方が他方の末尾に丸ごと在る。前に語が足された、より詳しい言い方）/ 別。併せて、今の表示の印が同じかどうか。
    関係の名は観察の分けで、「同じ場所と見なす」決まりではない。
v0.5（281 節。道具の表示の直し 1 つと、記録の足し 1 つ。票・回答・経験は変えない）:
  - 入口.照会 の「保存した行」の候補から、その行の話者自身の名詞を外す（波は話者自身を物にしないのに、v0.4 までの表示は話者との組も候補 ID に並べていた）。照合も話者を除いて見る。
  - 入口.照会 の「保存した行」に、部分一致の形を足す: 問いの句が行の句の前の部分 / 後ろの部分 / 途中 / 行の句が問いの句の一部。観察の分けで、同じ物と見なす決まりではない。
v0.6（284 節。研究担当 #711 の (2)(4)。見るだけで、票・回答・経験は変えない）:
  - 点「波.付かない名詞」を足す（行ごとに 1 つ）。どの述語にも付かなかった名詞（話者自身を除く）を、原文の位置を保ったまま並べる。
    印 = 付かない名詞なし / 付かない名詞あり: 組あり / 付かない名詞あり: 組なし。値 = 名詞ごとの 位置・役割・係り先の位置・助詞・句の範囲・句（題材の語）と、
    見分けの材料 3 つ（場所の名詞の下に在る / 場所を持つ述語より前 / その述語が連体で掛かる先）。場所の連なりに入った名詞（場所の一部）は並べない。
    どれを物の仮候補と見るかは道具は決めない。
  - 波.読み の組と、入口.照会 の問いの物に、「前の語」（句のすぐ前の語の 位置・品詞・役割・係り先の位置。句に入らなかった語を見る為）を足す。
  - 入口.照会 に「票にしない候補」（部分一致の行の 行・候補 ID・形）を足す。回答には使わない。
手で置いた値: 点と印の名、印の桁数 6、段の名。しきい値・係数は無い。乱数なし。
"""
from __future__ import annotations

import hashlib

import i49zzzzz_probe as P
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_where as W

VERSION = "読み落としの追跡 v0.6"
PT_READ, PT_KEEP, PT_ASK, PT_TRY, PT_LOOSE = "波.読み", "波.保存", "入口.照会", "波.仮候補", "波.付かない名詞"
NO_LOOSE, LOOSE_PAIRED, LOOSE_ALONE = "付かない名詞なし", "付かない名詞あり: 組あり", "付かない名詞あり: 組なし"
ACL = ("acl",)
SAME, HEAD_IN, TAIL_IN, APART = "同じ", "前を含む", "後ろを含む", "別"
NO_FORM, FORM_HAVE, FORM_NONE = "形が発動しない", "発動: 現行の組あり", "発動: 現行の組なし"
PAIRED = "組あり"
SAVED, AGAIN, UPDATE, SKIP, IDLE = "保存", "既出", "更新（取り下げ）", "数えない", "候補を作れず時間だけ進行"
NO_ITEM, NO_MATCH, HELD, USED = "対象が読めない", "合う候補なし", "候補は在るが保留", "根拠あり"
FIRST, UNLINKED = "初読", "未接続"
STAGES = ("文にはあった", "述語に付いた", "場所の候補に残った", "回答の根拠に使われた")
DIGITS = 6
_STARTS = ("循環.日", "入口.一問")


def sign(text):
    return hashlib.sha1(str(text).encode("utf-8")).hexdigest()[:DIGITS]


def cid(noun, place):
    return sign(noun) + "@" + sign(place)


def _span(table, pos):
    """名詞の句（複合で前に付く語を含む）の語の位置。"""
    return sorted([r["位置"] for r in table if r["係り先の位置"] == pos and r["依存ラベル"] == "compound" and r["位置"] != pos] + [pos])


def _shown_span(table, pos):
    """場所の表示（「の」で掛かる名詞の句を前に付けた形）の語の位置。"""
    mods = [r["位置"] for r in table if r["係り先の位置"] == pos and r["依存ラベル"] == "nmod" and r["UPOS"] in W.NOUNS
            and any(p in W.OF for p in r["付いた助詞"])]
    return sorted({x for m in mods for x in _span(table, m)} | set(_span(table, pos)))


def _tree(table, pos):
    """その語に掛かる語を全部含めた範囲 [始め, 終わり]（文に在った形。採った句が短くなったかを比べる為）。"""
    seen, todo = {pos}, [pos]
    while todo:
        cur = todo.pop()
        for r in table:
            if r["係り先の位置"] == cur and r["位置"] not in seen and r["依存ラベル"] != "punct":
                seen.add(r["位置"])
                todo.append(r["位置"])
    return [min(seen), max(seen)]


def _chain(table, pos, seen=()):
    """場所の名詞から「の」で掛かる名詞を上へ辿り切った並び（外側 → その名詞。句ごと）。"""
    mods = sorted((r["位置"] for r in table if r["係り先の位置"] == pos and r["依存ラベル"] == "nmod" and r["UPOS"] in W.NOUNS
                   and any(p in W.OF for p in r["付いた助詞"]) and r["位置"] not in seen and r["位置"] != pos))
    out = []
    for m in mods:
        out += _chain(table, m, tuple(seen) + (pos,))
    return out + [W.Y.phrase(table, pos)]


def relate(a, b):
    """2 つの連なり（印の並び）の関係の名。"""
    if a == b:
        return SAME
    short, long = (a, b) if len(a) <= len(b) else (b, a)
    if long[:len(short)] == short:
        return HEAD_IN
    if long[len(long) - len(short):] == short:
        return TAIL_IN
    return APART


def place_pairs(marks):
    """1 つの区切りの 波.読み の印から、同じ物の印を持つ組どうしの場所の関係を並べる（語を含まない）。"""
    rows = []
    for m in P.at(marks, PT_READ):
        for q in m["組"]:
            pred = [p for p in m["述語"] if p["述語の位置"] == q["述語の位置"]][0]
            place = [x for x in pred["採った場所"] if x["位置"] == q["場所の位置"]][0]
            rows.append(dict(行=m["行"], 候補=q["候補"], 連なりの印=place["連なりの印"]))
    out = []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if a["候補"].split("@")[0] == b["候補"].split("@")[0] and (a["行"], a["候補"]) != (b["行"], b["候補"]):
                out.append(dict(行=[a["行"], b["行"]], 候補=[a["候補"], b["候補"]], 表示の印が同じ=a["候補"] == b["候補"],
                                連なりの長さ=[len(a["連なりの印"]), len(b["連なりの印"])], 関係=relate(a["連なりの印"], b["連なりの印"])))
    return out


def _below(table, pos):
    """その語に掛かる語の位置の集まり（自分を除く。句読点を除く）。"""
    seen, todo = set(), [pos]
    while todo:
        cur = todo.pop()
        for r in table:
            if r["係り先の位置"] == cur and r["位置"] not in seen and r["位置"] != pos and r["依存ラベル"] != "punct":
                seen.add(r["位置"])
                todo.append(r["位置"])
    return seen


def _chain_pos(table, pos, seen=()):
    """連なり（_chain）に入る語の位置（複合で前に付く語を含む）。"""
    mods = [r["位置"] for r in table if r["係り先の位置"] == pos and r["依存ラベル"] == "nmod" and r["UPOS"] in W.NOUNS
            and any(p in W.OF for p in r["付いた助詞"]) and r["位置"] not in seen and r["位置"] != pos]
    out = set(_span(table, pos))
    for m in mods:
        out |= _chain_pos(table, m, tuple(seen) + (pos,))
    return out


def _before(table, span):
    """句のすぐ前の語（位置・品詞・役割・係り先の位置）。無ければ None。"""
    by = {r["位置"]: r for r in table}
    r = by.get(min(span) - 1)
    return None if r is None else dict(位置=r["位置"], 品詞=r["UPOS"], 役割=r["依存ラベル"], 係り先の位置=r["係り先の位置"], 助詞=r["付いた助詞"])


def view(text, who, parse, skip_neg=True):
    """1 行を、組を作る部品と同じ決まりで読んだ時に見える物。→ (印, 値, 連体の仮候補, 付かない名詞)。部品の状態には触らない。"""
    table = O.word_table(parse(text))
    by = {r["位置"]: r for r in table}
    rows = W.rows_of(text, parse)
    attached = {n["位置"] for r in rows for n in r["名詞"]}
    nouns = [dict(位置=r["位置"], 係り先の位置=r["係り先の位置"], 役割=r["依存ラベル"], 助詞=r["付いた助詞"], 句の範囲=_span(table, r["位置"]),
                  掛かる語を含めた範囲=_tree(table, r["位置"]), 述語に付いた=r["位置"] in attached) for r in table if r["UPOS"] in W.NOUNS]
    preds, pairs, cut = [], [], False
    for r in rows:
        places = [n for n in r["名詞"] if any(p in W.PLACE for p in n["助詞"])]
        others = [n for n in r["名詞"] if n not in places]
        out = bool(skip_neg and (r["否定"] or r["疑問"]))
        cut = cut or (out and bool(places))
        preds.append(dict(述語の位置=r["位置"], 否定=bool(r["否定"]), 疑問=bool(r["疑問"]),
                          係り先の位置=by[r["位置"]]["係り先の位置"], 係り先への役割=by[r["位置"]]["依存ラベル"],
                          付いた名詞=[dict(位置=n["位置"], 役割=by[n["位置"]]["依存ラベル"], 助詞=n["助詞"], 共有=n["共有"], 句の範囲=_span(table, n["位置"]),
                                       場所として採った=n in places, 話者自身=n["句"] == who) for n in r["名詞"]],
                          採った場所=[dict(位置=p["位置"], 句の範囲=_span(table, p["位置"]), 表示の範囲=_shown_span(table, p["位置"]), 表示=p["表示"],
                                       掛かる語を含めた範囲=_tree(table, p["位置"]), 連なり=_chain(table, p["位置"]),
                                       連なりの印=[sign(x) for x in _chain(table, p["位置"])]) for p in places]))
        if places and not out:
            pairs += [dict(述語の位置=r["位置"], 物の位置=n["位置"], 場所の位置=p["位置"], 候補=cid(n["句"], p["表示"]),
                           前の語=_before(table, _span(table, n["位置"]))) for n in others if n["句"] != who for p in places]
    tries = []
    for p in preds:                                                # v0.3: 連体の先の名詞（仮候補。記録だけ）
        head = by.get(p["係り先の位置"])
        if p["採った場所"] and p["係り先への役割"] in ACL and head is not None and head["UPOS"] in W.NOUNS:
            tries.append(dict(述語の位置=p["述語の位置"], 仮候補の位置=head["位置"], 仮候補の役割=head["依存ラベル"], 仮候補の助詞=head["付いた助詞"],
                              句の範囲=_span(table, head["位置"]), 句=W.Y.phrase(table, head["位置"]), 否定か疑問=p["否定"] or p["疑問"],
                              現行の組の数=sum(q["述語の位置"] == p["述語の位置"] for q in pairs)))
    place_preds = [p for p in preds if p["採った場所"]]                  # v0.6: どの述語にも付かなかった名詞（記録だけ）
    under = set().union(*[_below(table, x["位置"]) for p in place_preds for x in p["採った場所"]]) if place_preds else set()
    inside = set().union(*[_chain_pos(table, x["位置"]) for p in place_preds for x in p["採った場所"]]) if place_preds else set()
    first = min((p["述語の位置"] for p in place_preds), default=None)
    heads = {p["係り先の位置"] for p in place_preds if p["係り先への役割"] in ACL}
    loose = [dict(位置=r["位置"], 役割=r["依存ラベル"], 係り先の位置=r["係り先の位置"], 助詞=r["付いた助詞"], 句の範囲=_span(table, r["位置"]),
                  句=W.Y.phrase(table, r["位置"]), 場所の名詞の下に在る=r["位置"] in under,
                  場所を持つ述語より前=first is not None and r["位置"] < first, 述語が連体で掛かる先=r["位置"] in heads)
             for r in table if r["UPOS"] in W.NOUNS and r["位置"] not in attached and r["依存ラベル"] != "compound" and r["位置"] not in inside and W.Y.phrase(table, r["位置"]) != who]
    with_place = [r for r in table if r["UPOS"] in W.NOUNS and any(p in W.PLACE for p in r["付いた助詞"])]
    kept = [p for p in preds if p["採った場所"]]
    live = [p for p in kept if not (skip_neg and (p["否定"] or p["疑問"]))]
    if pairs:
        label = PAIRED
    elif not rows:
        label = "述語が無い" + ("（場所の助詞の名詞は文に在る）" if with_place else "")
    elif not kept:
        label = "場所の助詞の名詞が文に無い" if not with_place else "場所の助詞の名詞は文に在るが述語に付かない"
    elif not live:
        label = "否定・疑問の行で除いた"
    elif any(not n["場所として採った"] for p in live for n in p["付いた名詞"]):
        label = "場所は在るが付いた名詞が話者自身だけ"
    else:
        free = [n for n in nouns if not n["述語に付いた"]]
        label = "場所は在るが物の名詞が付かない" + ("（文には述語に付かない名詞が在る）" if free else "（文にほかの名詞が無い）")
    return label, dict(文中の名詞=nouns, 述語=preds, 組=pairs, 除いた述語が在る=cut), tries, loose


def seen_line(line, who, parse, skip_neg=True):
    """波.読み の印を置く。→ 印の名（集めていなければ None で、解析もしない）。"""
    if not P.on():
        return None
    label, data, tries, loose = view(line["文"], who, parse, skip_neg)
    P.mark(PT_READ, label, 行=int(line["ID"]), 読み=FIRST, 違和感=UNLINKED, 再読=UNLINKED, **data)
    P.mark(PT_TRY, NO_FORM if not tries else FORM_HAVE if all(t["現行の組の数"] for t in tries) else FORM_NONE, 行=int(line["ID"]), 仮候補=tries,
           票にした="しない")
    P.mark(PT_LOOSE, NO_LOOSE if not loose else LOOSE_PAIRED if data["組"] else LOOSE_ALONE, 行=int(line["ID"]), 名詞=loose, 票にした="しない")
    return label


def _route(did):
    return (SAVED if did == "聞かせた" else AGAIN if did == "数えない（同じ出どころ）" else UPDATE if did.startswith("取り下げた")
            else IDLE if did.startswith("時間だけ進めた") else SKIP)


def kept_line(line, steps, gap):
    """波.保存 の印を、刻みごとに 1 つ置く。"""
    if not P.on():
        return
    for s in steps:
        route = _route(s["した事"])
        P.mark(PT_KEEP, route, 行=int(line["ID"]), 候補=cid(*s["組"]) if s.get("組") else None, した事=s["した事"],
               最初の欠け=gap if route == IDLE else None, 読み=FIRST)


def _speaker(talk, line_id):
    """その行の話者の名（行頭の「名「…」」の形。無ければ None）。思考の波と同じ読み方。"""
    import i49zzzzz_think_wave as T
    lines = talk.get("行") or []
    i = int(line_id) - 1
    return T.speaker_of(lines[i]) if 0 <= i < len(lines) else None


def _part_shape(item, noun):
    """問いの句 item と行の句 noun（文字列。どちらかがもう一方を含む）の重なり方の名。"""
    if noun in item:
        return "行の句が問いの句の一部"
    return "問いの句が行の句の前の部分" if noun.startswith(item) else "問いの句が行の句の後ろの部分" if noun.endswith(item) else "問いの句が行の句の途中"


def asked(talk, question, parse, res):
    """入口.照会 の印を置く。問いから取れた対象、保存した行との照合、波の候補、根拠の行を、行と候補 ID で結ぶ。"""
    if not P.on():
        return
    wr = res.get("物の場所")
    if wr is None:
        P.mark(PT_ASK, "場所の問いでない", 問いの物=[], 保存した行=[], 候補=[], 根拠の行=[])
        return
    table = O.word_table(parse(question))
    items = wr["問いの物"]
    qn = [dict(位置=r["位置"], 句の範囲=_span(table, r["位置"]), 対象の印=sign(W.Y.phrase(table, r["位置"])),
               前の語=_before(table, _span(table, r["位置"]))) for r in table
          if r["UPOS"] in W.NOUNS and r["原形"] not in W.WH and r["依存ラベル"] != "compound"]
    rows, hit, part = [], 0, 0
    for k in talk["波"]["保存"]["行"]:
        who = _speaker(talk, k["ID"])
        names = [n["句"] for n in k["ほかの名詞"] if n["句"] != who]
        how = "一致" if any(n in items for n in names) else "部分一致" if any(i in n or n in i for n in names for i in items) else "不一致"
        hit, part = hit + (how == "一致"), part + (how == "部分一致")
        shape = sorted({_part_shape(i, n) for n in names for i in items if i != n and (i in n or n in i)}) if how == "部分一致" else []
        rows.append(dict(行=int(k["ID"]), 述語の位置=k["述語の位置"], 照合=how, 部分一致の形=shape, 否定=bool(k["否定"]), 疑問=bool(k["疑問"]),
                         候補=[cid(n, p["表示"]) for n in names for p in k["場所"]]))
    cands = []
    for c in (res.get("思考の波") or {}).get("候補", []):
        ids = [cid(*p["組"]) for p in c["出典"]] or [cid(i, c["場所"]) for i in items]
        cands.append(dict(候補=ids, 支持=float(c["支持"]), 票の行=[int(e["ID"]) for p in c["出典"] for e in p["行"] if not e.get("取り下げ")],
                          取り下げた票の行=[int(e["ID"]) for p in c["出典"] for e in p["行"] if e.get("取り下げ")],
                          出どころ不明の行=[int(u["ID"]) for u in c["不明の出典"]], 場所の行=[int(x) for x in c["場所の行"]]))
    used = sorted({int(g[k]) for g in res["根拠"] for k in ("行", "出来事の行", "規則の行") if g.get(k) is not None})
    label = (NO_ITEM if not items else NO_MATCH + ("（部分一致の行が在る）" if part else "") if not hit
             else USED if used else HELD)
    aside = [dict(行=r["行"], 候補=r["候補"], 形=r["部分一致の形"], 票にした="しない") for r in rows if r["照合"] == "部分一致"]
    P.mark(PT_ASK, label, 問いの物=qn, 保存した行=rows, 候補=cands, 根拠の行=used, 場所の表示の数=len(cands), 票にしない候補=aside)


def split(marks):
    """印の並びを、日（循環.日）・一問（入口.一問）の始まりで分ける。行の番号は区切りごとに振り直される。"""
    out = [[]]
    for m in marks:
        if m["点"] in _STARTS and out[-1]:
            out.append([])
        out[-1].append(m)
    return out


def follow(marks, line):
    """1 つの区切りの印から、その行が通った段を追う（語を含まない）。
    → 読み（印）・保存の経路・候補 ID・問いごとの（照合・票に入った・根拠に入った）・最初に落ちた段（最後の問いについて。落ちなければ None）。"""
    line = int(line)
    read = [m for m in P.at(marks, PT_READ) if m["行"] == line]
    keep = [m for m in P.at(marks, PT_KEEP) if m["行"] == line]
    ids = [m["候補"] for m in keep if m["候補"]] or [p["候補"] for m in read for p in m["組"]]
    asks = []
    for m in P.at(marks, PT_ASK):
        mine = [r for r in m["保存した行"] if r["行"] == line]
        asks.append(dict(印=m["印"], 保存した行に在る=bool(mine), 照合=sorted({r["照合"] for r in mine}),
                         票に入った=any(line in c["票の行"] for c in m["候補"]), 根拠に入った=line in m["根拠の行"]))
    attached = bool(read) and any(not n["場所として採った"] and not n["話者自身"] for p in read[-1]["述語"] for n in p["付いた名詞"])
    undone = sorted({m["行"] for m in P.at(marks, PT_KEEP) if m["印"] == UPDATE and m["候補"] in ids and m["行"] != line})
    paired = bool(read) and read[-1]["印"] == PAIRED
    saved = any(m["印"] in (SAVED, AGAIN) for m in keep)
    last = asks[-1] if asks else None
    if not read or not read[-1]["文中の名詞"]:
        lost = STAGES[0]
    elif not attached:
        lost = STAGES[1]
    elif not (paired and saved) or (last is not None and "一致" not in last["照合"]):
        lost = STAGES[2]
    elif last is not None and not last["根拠に入った"]:
        lost = STAGES[3]
    else:
        lost = None
    return dict(行=line, 読み=[m["印"] for m in read], 保存=[m["印"] for m in keep], 候補=ids, 問いごと=asks, 最初に落ちた段=lost,
                票を取り下げられた=bool(undone) or any(line in c["取り下げた票の行"] for m in P.at(marks, PT_ASK) for c in m["候補"]), 取り下げた行=undone,
                違和感=UNLINKED, 再読=UNLINKED)
