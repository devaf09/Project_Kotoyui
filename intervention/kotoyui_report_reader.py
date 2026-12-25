"""報告の読み v0.1（完成の道。docs/completion_track.md の 4 節）。小さな認知循環 v0.2 の「読む」の部品。

ねらい: 会話の 1 行から、「誰が、何が、どこに在ると言ったか（在ると言ったか、無いと言ったか）」と、
  「その行の述語が、自分で見た・した事か、無いと言う事か、自分の話を引っ込める事か」を読む。決まりを書き並べず、教えた例から学んだ板（票の板）で読む。
読む順:
  1. 行を「話者」と「発話」に分ける（話者「発話」の形。形が違えば話者なし）。発話を文に分け（。！？）、文ごとに解析の口に掛ける。
  2. 名詞の句を切り出す。句 = 名詞と、それに「の」で掛かる名詞・数・複合の前の語・1 語の形容の語。代名詞は句の中身に入れない。
  3. 句ごとに手がかりを作り、句の板で札を読む: 場所（在ると言った場所）/ 無い場所（無いと言った場所）/ 物（場所を言われている物）/ 他。
  4. 2 回目の読み: 周りの句の札（掛かる先の句・同じ語に掛かる句・行のほかの句に物や場所が在るか）を手がかりに足して、句 2 の板で読み直す。札が動かなくなるまで（上限 AROUND_TIMES 回）。
  5. 述語の候補（動詞・形容詞・述語に成っている名詞。「て」の後ろの補いの動詞は前の語にまとめる）ごとに手がかりを作り、述語の板で札を読む:
     有（話し手が自分で見た・した、済んだ事）/ 無（無いと言う）/ 取（自分の話を引っ込める語）/ 他。
  6. 読み直し: 物の札が付いたのに、場所の札が 1 つも無い行では、他 と読んだ句のうち、場所の票が一番高い句を場所と読む（fill_place）。
  7. 行い（行ごとのまとめ。確かめに使う）: 取 > 有 > 無 > 他（act_of）。
  8. 問いは、「どこ」が在れば場所の問い。問いの物 = 「どこ」でない名詞の句（物の札が付いた句を先に取る）。
手がかり（板に渡す文字列）: 句 = 付いた助詞、掛かる先の語と品詞、掛かり方、打ち消し、問いの形、掛かる先の先、並んだ句の助詞、語の役の板の読み、句の頭の語と漢字、次の文の形。
  述語 = 語と品詞、済んだ形（た）、打ち消し、付いた助動詞や助詞、掛かる先、主の人（話し手・相手・ほかの人）、札の付いた句を取るか、「〜のは X だ」の形、語の役の板の席の読み。
  打ち消し = その語に助動詞「ない・ぬ・ん」が付く、または語が形容詞「無い・ない」。板に渡す手がかりの 1 つで、これだけで札は決めない。
教えた例の形（tools/kotoyui_loop2_teach.py が読む）: 「行い<TAB>話者「…{物}…[場所]…(無い場所)…〈有〉…《無》…【取】…」」。印の無い句と述語は 他。
句の鍵: 中身の語（片仮名は平仮名に寄せる）の集まり。場所どうし・物どうしは、片方の中身がもう片方に全部含まれれば同じと読む（「棚」と「玄関の棚」）。
手で置いた値: 句に入れる掛かり方（の・複合・数・1 語の形容）、打ち消しの語 3 つと形容詞 2 つ、補いの動詞の一覧（HELPERS）、中身を持たない名詞の一覧（FORMAL）、
  話し手・相手を指す語の一覧（ME・YOU）、手がかりの作り方、問いの語（WHERE）、2 回目の読みの回数の上限（AROUND_TIMES）。札を決めるしきい値は無い。
乱数なし。
"""
from __future__ import annotations

import json
import os

import kotoyui_role_board as RB
import kotoyui_tally as TL

VERSION = "報告の読み v0.1"
QUOTE_L, QUOTE_R = "「", "」"
NOMINAL = ("NOUN", "PROPN", "PRON")
CONTENT = ("NOUN", "PROPN", "NUM")
NEG_AUX, NEG_ADJ = ("ない", "ぬ", "ん"), ("無い", "ない")
WHERE = ("どこ", "何処", "どちら")
FORMAL = ("はず", "つもり", "まま", "こと", "よう", "ため", "わけ", "せい", "通り", "とおり", "気")   # 中身を持たない名詞（前の語を句として残す）
ME = ("私", "僕", "俺", "わたし", "ぼく", "おれ", "わし", "あたし", "うち", "自分", "こちら", "わたくし", "オレ", "ボク", "当方")
YOU = ("あなた", "君", "お前", "あんた", "きみ", "おまえ", "そっち", "そちら", "貴方", "おたく")
SURU = ("する", "できる", "いたす", "致す", "なさる", "くださる", "下さる", "願う")
ENDS = "。！？!?"
NP_LABELS = ("他", "物", "場所", "無い場所")
PRED_LABELS = ("他", "有", "無", "取")
ACT_LABELS = ("他", "有った", "無かった", "取り下げ")
PLACE, NOPLACE, THING, OTHER = "場所", "無い場所", "物", "他"
DID, NONE_THERE, BACK = "有", "無", "取"
SAW, GONE, TAKE_BACK = "有った", "無かった", "取り下げ"
MARKS = {"{": ("}", THING), "[": ("]", PLACE), "(": (")", NOPLACE), "〈": ("〉", DID), "《": ("》", NONE_THERE), "【": ("】", BACK)}
TE = ("て", "で")
AROUND_TIMES = 3                                                      # 2 回目の読みを繰り返す回数の上限（手で置いた値）
HELPERS = ("くる", "来る", "いく", "行く", "おく", "しまう", "みる", "いる", "ある", "おる", "まいる", "参る", "くれる", "もらう", "あげる",
           "いただく", "くださる", "下さる", "ちゃう", "とく", "てる", "いらっしゃる", "ござる", "ほしい", "欲しい")   # 「て」の後ろで補いに成る動詞
HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.join(HERE, "..", "assets", "loop2", "boards.json")
ROLE_BOARD = os.path.join(HERE, "..", "assets", "loop2", "role_board.json.gz")


def split_line(line):
    """話者「発話」 → (話者, 発話)。形が違えば (None, 行)。"""
    line = line.strip()
    if QUOTE_L in line and line.endswith(QUOTE_R):
        who, rest = line.split(QUOTE_L, 1)
        if who.strip():
            return who.strip(), rest[:-1]
    return None, line


def fold(s):
    """片仮名を平仮名に寄せる（ハサミ と はさみ を同じ鍵にする）。"""
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)


def strip_marks(text):
    """印つきの文 → (印を外した文, [(始まり, 終わり, 札)])。"""
    out, spans, stack = [], [], []
    for c in text:
        if c in MARKS:
            stack.append((MARKS[c][0], MARKS[c][1], len(out)))
        elif stack and c == stack[-1][0]:
            _, lab, start = stack.pop()
            spans.append((start, len(out), lab))
        else:
            out.append(c)
    assert not stack, "閉じていない印: " + text
    return "".join(out), spans


# ---- 文に分ける、語の並びを直す ----

def split_sents(text):
    """発話を、文の終わりの印（。！？）で分ける。解析の文の分け方は使わない（語の途中で分かれる事が在った）。"""
    out, cur = [], ""
    for c in text:
        cur += c
        if c in ENDS:
            out.append(cur)
            cur = ""
    if cur.strip():
        out.append(cur)
    merged = []
    for x in out:                                   # 印だけの切れ端は、前の文に付ける
        if merged and not x.strip(ENDS + " 　"):
            merged[-1] += x
        else:
            merged.append(x)
    return [x for x in merged if x.strip()]


def _hira(c):
    return "ぁ" <= c <= "ゖ"


def repair(toks):
    """解析の直し: 動詞・形容詞と付いた語のうち、見出し語が平仮名で終わらず、「する」の類も付いていない物は、名詞として読む
    （「戸棚って」「充電器なくした」の名詞が、動詞に取られる事が在った）。"""
    out = []
    for t in toks:
        if t[2] in ("VERB", "ADJ") and t[1] and not _hira(t[1][-1]) and t[1] == t[5]:
            if not any(k[3] == t[0] and k[4] in ("aux", "fixed") and k[1] in SURU for k in toks):
                t = (t[0], t[1], "NOUN", t[3], t[4], t[5])
        out.append(tuple(t))
    return out


# ---- 文の中の形 ----

def _kids(toks):
    kids = {t[0]: [] for t in toks}
    for t in toks:
        if t[3] and t[3] != t[0] and t[3] in kids:
            kids[t[3]].append(t)
    return kids


def negated(toks, kids, i):
    """語 i が打ち消されているか: 助動詞「ない・ぬ・ん」が付く（だ に付いた物も）、または自分が形容詞「無い・ない」。"""
    t = toks[i - 1]
    if t[2] == "ADJ" and t[1] in NEG_ADJ:
        return True
    for k in kids[i]:
        if k[4] in ("aux", "cop", "fixed"):
            if k[2] == "AUX" and k[1] in NEG_AUX:
                return True
            if any(g[4] == "fixed" and g[1] in NEG_AUX + NEG_ADJ for g in kids[k[0]]):
                return True
    return False


def asking(toks):
    """文が問いの形か: ？ が在る、または終わりの語が「か・かな・っけ・かしら」。"""
    words = [t for t in toks if t[2] != "PUNCT"]
    if any(t[5] in ("？", "?") for t in toks):
        return True
    return bool(words) and words[-1][5] in ("か", "かな", "っけ", "かしら")


def _inside(toks, kids, t):
    """ほかの句の中に入る語か（「の」で名詞に掛かる・複合の前の語・数）。"""
    if t[4] in ("compound", "nummod"):
        return True
    head = toks[t[3] - 1] if t[3] and t[3] != t[0] else None
    if t[4] == "nmod" and head is not None and head[2] in NOMINAL + ("NUM",) and head[1] not in FORMAL:
        if any(k[4] == "case" and k[5] == "の" for k in kids[t[0]]):
            return True
        return head[0] == t[0] + 1 and not kids[t[0]]                # 助詞なしで、すぐ後ろの名詞に掛かる語（「茶｜箪笥」）
    return False


def phrases(toks):
    """1 文の語の並び → 名詞の句の並び。句 = {頭, 語（中身の語の番号）, 句（表の形）, 鍵（中身の語の集まり）, 品詞}。"""
    kids = _kids(toks)
    out = []
    for t in toks:
        if t[2] not in NOMINAL or _inside(toks, kids, t):
            continue
        span, todo = {t[0]}, [t[0]]
        while todo:
            i = todo.pop()
            for k in kids[i]:
                if _inside(toks, kids, k) and k[2] in NOMINAL + ("NUM",):
                    span.add(k[0])
                    todo.append(k[0])
                elif k[2] == "ADJ" and k[4] in ("acl", "amod") and k[0] < i and not [g for g in kids[k[0]] if g[2] not in ("AUX",)]:
                    span.add(k[0])
        body = sorted(i for i in span if toks[i - 1][2] in CONTENT or toks[i - 1][2] == "ADJ")
        pos = t[2]
        if pos == "PRON":
            if body:                                                 # 名詞が「の」で掛かった代名詞は、名詞として読む（「山田さんのお宅」）
                body, pos = sorted(body + [t[0]]), "NOUN"
            else:
                body = [t[0]]
        start = min(body) if body else t[0]
        text = "".join(x[5] for x in toks[start - 1:t[0]])
        key = sorted({fold(toks[i - 1][1]) for i in body})
        out.append(dict(頭=t[0], 語=body, 句=text, 鍵=key, 品詞=pos, 頭の語=t[1]))
    return out


def same(a, b):
    """鍵どうしが同じ物を指すか: 片方の中身が、もう片方に全部含まれる。"""
    a, b = set(a), set(b)
    return bool(a) and bool(b) and (a <= b or b <= a)


# ---- 手がかり ----

def _role_top(dist):
    return max(RB.ROLES, key=lambda r: dist[r]) if dist else "?"


def _kanji(word):
    """語の中の漢字（字ごとの手がかりに使う。「見間違い」「思い違い」の「違」、「倉庫」「金庫」の「庫」）。"""
    return [c for c in word if "\u4e00" <= c <= "\u9fff"]


def phrase_feats(toks, ph, all_ph, role_board=None):
    """句 1 つの手がかり。"""
    kids = _kids(toks)
    h = toks[ph["頭"] - 1]
    g = toks[h[3] - 1] if h[3] and h[3] != h[0] else None
    gg = toks[g[3] - 1] if g is not None and g[3] and g[3] != g[0] else None
    cases = RB.case_of(toks, h[0])
    cop = [k for k in kids[h[0]] if k[4] == "cop" and k[5] != "なら"]
    nara = any(k[5] == "なら" for k in kids[h[0]])                  # 「〜なら」は、話題を出す助詞として読む
    p = "".join(cases) or ("なら" if nara else "だ" if cop else "φ")
    is_pred = bool(cop) or g is None
    neg = negated(toks, kids, h[0]) if is_pred else (negated(toks, kids, g[0]) if g is not None else False)
    root = next((t for t in toks if not t[3] or t[3] == t[0]), toks[0])
    rneg = negated(toks, kids, root[0])
    ask = asking(toks)
    gl, gp = (g[1], g[2]) if g is not None else ("ROOT", "ROOT")
    f = ["p=" + p, "dep=" + h[4], "g=" + gl, "gpos=" + gp, "p|g=" + p + "|" + gl, "p|gpos=" + p + "|" + gp,
         "neg=%d" % neg, "p|neg=%s|%d" % (p, neg), "g|neg=%s|%d" % (gl, neg), "ask=%d" % ask, "neg|ask=%d|%d" % (neg, ask),
         "p|neg|ask=%s|%d|%d" % (p, neg, ask), "pos=" + h[2], "n=" + h[1], "pred=%d" % is_pred, "rneg=%d" % rneg,
         "p|rneg=%s|%d" % (p, rneg), "p|g|neg=%s|%s|%d" % (p, gl, neg)]
    f += ["c=" + c for c in cases]
    f.append("nl=" + h[1][-1])
    f += ["k=" + c for c in _kanji(h[1])]
    if cop:
        f.append("cop=" + cop[0][1])
    if gg is not None:
        f += ["gg=" + gg[1], "gdep=" + g[4], "p|gg=" + p + "|" + gg[1]]
    if g is not None:
        f += ["ga=" + k[1] for k in kids[g[0]] if k[4] in ("aux", "fixed", "mark") or (k[4] == "cop")]
        for k in kids[g[0]]:
            if k[4] == "mark" and kids[k[0]]:
                f += ["ga=" + x[1] for x in kids[k[0]] if x[4] == "fixed"]
    f += ["sa=" + k[1] for k in kids[h[0]] if k[4] in ("aux", "cop", "mark", "fixed")]
    order = [x["頭"] for x in all_ph]
    at = order.index(ph["頭"])
    f += ["first=%d" % (at == 0), "last=%d" % (at == len(order) - 1), "mods=%d" % min(2, len(ph["語"]) - 1)]
    for x in all_ph:                                               # 同じ語に掛かる、ほかの句の助詞
        if x["頭"] == ph["頭"]:
            continue
        xh = toks[x["頭"] - 1]
        if xh[3] == h[3] and g is not None:
            f.append("sib=" + ("".join(RB.case_of(toks, xh[0])) or "φ"))
        if xh[3] == h[0]:                                         # 自分が述語の時の、掛かって来る句
            f.append("arg=" + ("".join(RB.case_of(toks, xh[0])) or "φ"))
    if role_board is not None:
        nr = RB.noun_role(role_board, h[1]) if h[2] != "PRON" else None
        seat = (RB.COP, "") if is_pred else (RB.seat_case(cases), gl)
        sr = RB.seat_role(role_board, seat)
        f += ["nr=" + _role_top(nr), "sr=" + _role_top(sr), "nr|p=" + _role_top(nr) + "|" + p, "nr|sr=" + _role_top(nr) + "|" + _role_top(sr)]
        if g is not None and not is_pred:                          # 掛かる先の語が、「に」「で」の席に何を取る語か
            f += ["g%s=%s" % (c, _role_top(RB.seat_role(role_board, (c, gl)))) for c in ("に", "で")]
    return f


def _person(t, role_board=None):
    """語 → 人の組: 1（話し手）/ 2（相手）/ 人（名前・人の役の名詞）/ None。"""
    if t[1] in ME or t[5] in ME:
        return "1"
    if t[1] in YOU or t[5] in YOU:
        return "2"
    if t[2] == "PROPN":
        return "人"
    if t[2] == "NOUN" and role_board is not None:
        nr = RB.noun_role(role_board, t[1])
        if nr and _role_top(nr) == "人":
            return "人"
    return None


def _chain(toks, kids, i):
    """語 i の「て」の後ろに続く補いの動詞（見て＋くる、置いて＋おく）の番号の並び。"""
    out = []
    while i + 2 <= len(toks):
        te, nxt = toks[i], toks[i + 1]                     # i は 1 始まりなので、toks[i] は次の語
        if te[5] in TE and te[3] == i and te[4] == "mark" and nxt[2] in ("VERB", "AUX") and nxt[4] != "fixed" and nxt[1] in HELPERS:
            out.append(nxt[0])
            i = nxt[0]
        else:
            break
    return out


def predicates(toks):
    """1 文の語の並び → 述語の候補の番号。動詞・形容詞（補いの動詞と付属の語は除く）と、述語に成っている名詞（だ が付く・文の根・助動詞が付く）。"""
    kids = _kids(toks)
    helper = set()
    for t in toks:
        if t[2] in ("VERB", "ADJ"):
            helper |= set(_chain(toks, kids, t[0]))
    out = []
    for t in toks:
        if t[0] in helper or t[4] in ("fixed", "aux"):
            continue
        if t[2] in ("VERB", "ADJ"):
            out.append(t[0])
        elif t[2] in ("NOUN", "PROPN"):
            root = not t[3] or t[3] == t[0]
            if root or any(k[4] in ("cop", "aux") and k[5] != "なら" for k in kids[t[0]]):
                out.append(t[0])
        elif t[2] == "ADV" and any(k[4] == "aux" and k[1] in SURU for k in kids[t[0]]):      # 「うっかり＋する」の形
            out.append(t[0])
    return out


def pred_feats(toks, i, mark, role_board=None):
    """述語 1 つの手がかり。mark = {句の頭の番号: 句の札}（同じ文の中）。"""
    kids = _kids(toks)
    t = toks[i - 1]
    chain = _chain(toks, kids, i) if t[2] in ("VERB", "ADJ") else []
    group = [i] + chain
    last = toks[group[-1] - 1]

    def has(j, words, deps=("aux", "mark")):
        return any(k[4] in deps and k[5] in words for k in kids[j])
    past = any(has(j, ("た", "だ")) for j in group) and not (t[2] in ("NOUN", "PROPN") and not has(i, ("た",)))
    tara = any(has(j, ("たら",)) for j in group)
    neg = any(negated(toks, kids, j) for j in group)
    head = toks[last[3] - 1] if last[3] and last[3] != last[0] and last[3] not in group else None
    if head is None and t[3] and t[3] != t[0] and t[3] not in group:
        head = toks[t[3] - 1]
    gl = head[1] if head is not None else "ROOT"
    gdep = (last[4] if head is not None and last[3] == head[0] else t[4]) if head is not None else "ROOT"
    gper = _person(head, role_board) if head is not None else None
    aux = [toks[j - 1][1] for j in chain]
    for j in group:
        for k in kids[j]:
            if k[4] in ("aux", "mark", "cop") and k[1] not in ("た", "ます", "です") and k[0] not in group:
                aux.append(k[1])
                aux += [g[1] for g in kids[k[0]] if g[4] == "fixed"]
    nomi = has(i, ("の",), ("mark",)) and any(k[4] == "case" and k[5] in ("は", "が", "も") for k in kids[i])
    gpast = head is not None and (has(head[0], ("た", "だ")) or any(has(j, ("た", "だ")) for j in _chain(toks, kids, head[0])))
    tail = max([j for j in group] + [k[0] for j in group for k in kids[j] if k[4] in ("aux", "fixed", "mark") and k[0] > j])
    rel = head is not None and t[4] == "acl" and head[2] in ("NOUN", "PROPN") and head[0] == tail + 1 and head[1] not in FORMAL + ("もの", "ところ", "の", "ばかり")
    advs, args, who, labs = [], [], [], []
    for j in group:
        for k in kids[j]:
            if k[0] in group:
                continue
            if k[4] == "advmod" or (k[4] in ("obl", "nmod") and k[2] in ("NOUN", "ADV") and not RB.case_of(toks, k[0])):
                advs.append(k[1])
            if k[2] in NOMINAL and k[4] in ("nsubj", "obl", "obj", "nmod", "dislocated", "advcl"):
                pc = "".join(RB.case_of(toks, k[0])) or "φ"
                args.append((pc, k[1]))
                per = _person(k, role_board)
                if per and (k[4] == "nsubj" or "が" in pc or "は" in pc or pc == "φ" or "の" in pc):
                    who.append(per)
                if k[0] in mark and mark[k[0]] != OTHER:
                    labs.append(mark[k[0]])
    if t[0] in mark and mark[t[0]] != OTHER:                      # 自分が、札の付いた句（「金庫の中だ」）
        labs.append(mark[t[0]])
    for k in kids[i]:                                             # 名詞の述語に「の」で掛かる語（僕の・先週の・別の）
        if t[2] in ("NOUN", "PROPN") and k[4] in ("nmod", "det", "amod", "acl") and k[0] not in group:
            per = _person(k, role_board)
            if per:
                who.append(per)
            if role_board is not None and k[2] == "NOUN":
                nr = RB.noun_role(role_board, k[1])
                advs.append("役:" + _role_top(nr))
            advs.append("掛:" + k[1])
    cls = "場" if any(x in (PLACE, NOPLACE) for x in labs) else "–"
    sub = "".join(sorted(set(who))) or "φ"
    ask = asking(toks)
    is_root = not t[3] or t[3] == t[0] or (chain and (not last[3] or last[3] == last[0]))
    f = ["l=" + t[1], "pos=" + t[2], "past=%d" % past, "neg=%d" % neg, "tara=%d" % tara, "ask=%d" % ask, "root=%d" % bool(is_root),
         "g=" + gl, "gdep=" + gdep, "nomi=%d" % nomi, "sub=" + sub, "cls=" + cls,
         "l|pn=%s|%d|%d" % (t[1], past, neg), "l|g=%s|%s" % (t[1], gl), "l|sub=%s|%s" % (t[1], sub),
         "pn|g=%d|%d|%s" % (past, neg, gl), "pos|pn=%s|%d|%d" % (t[2], past, neg), "pos|pn|g=%s|%d|%d|%s" % (t[2], past, neg, gl),
         "cls|pn=%s|%d|%d" % (cls, past, neg), "cls|pn|g=%s|%d|%d|%s" % (cls, past, neg, gl), "cls|pn|sub=%s|%d|%d|%s" % (cls, past, neg, sub),
         "pn|ask=%d|%d|%d" % (past, neg, ask), "nomi|g=%d|%s" % (nomi, gl), "pos|sub=%s|%s" % (t[2], sub),
         "l|neg=%s|%d" % (t[1], neg), "l|past=%s|%d" % (t[1], past), "gdep|pn=%s|%d|%d" % (gdep, past, neg), "l|gdep=%s|%s" % (t[1], gdep)]
    f += ["gpast=%d" % gpast, "rel=%d" % rel, "pn|gpast|gdep=%d|%d|%d|%s" % (past, neg, gpast, gdep), "pn|rel=%d|%d|%d" % (past, neg, rel),
          "cls|pn|rel=%s|%d|%d|%d" % (cls, past, neg, rel), "l|rel=%s|%d" % (t[1], rel)]
    if gper:
        f += ["gper=" + gper, "nomi|gper=%d|%s" % (nomi, gper)]
    f += ["x=" + x for x in aux] + ["l|x=%s|%s" % (t[1], x) for x in aux] + ["pn|x=%d|%d|%s" % (past, neg, x) for x in aux]
    f += ["adv=" + x for x in advs] + ["pn|adv=%d|%d|%s" % (past, neg, x) for x in advs]
    f += ["arg=%s|%s" % a for a in args] + ["argp=" + a[0] for a in args]
    f += ["lab=" + x for x in sorted(set(labs))]
    for k in kids[i]:                                             # 「（誰かが）〜したのは X だ」の形: 前の節の主の人と、その述語
        if k[4] in ("csubj", "csubj:outer") and k[2] in ("VERB", "ADJ"):
            per = sorted({_person(x, role_board) for x in kids[k[0]] if x[2] in NOMINAL and _person(x, role_board)})
            cp = "".join(per) or "φ"
            f += ["cleft=1", "cleft|per=" + cp, "cleft|per|pos=%s|%s" % (cp, t[2]), "cleft|per|pn=%s|%d|%d" % (cp, past, neg)]
    f.append("nl=" + t[1][-1])
    f += ["k=" + c for c in _kanji(t[1])] + ["k|pn=%s|%d|%d" % (c, past, neg) for c in _kanji(t[1])]
    if role_board is not None and t[2] in ("VERB", "ADJ"):          # この述語が、どの助詞の席に何を取る語か
        sig = [c + _role_top(RB.seat_role(role_board, (c, t[1]))) for c in ("に", "で", "を", "が")]
        f += ["s=" + x for x in sig] + ["s|pn=%s|%d|%d" % (x, past, neg) for x in sig] + ["sig=" + "".join(sig), "sig|pn=%s|%d|%d" % ("".join(sig), past, neg)]
    return f


def next_feats(toks):
    """次の文の形の手がかり（次の文が無ければ nx=0 だけ）: 根の語の打ち消し、根の語、助詞つきの名詞の句が在るか。"""
    if toks is None:
        return ["nx=0"]
    kids = _kids(toks)
    root = next((t for t in toks if not t[3] or t[3] == t[0]), toks[0])
    neg = negated(toks, kids, root[0])
    own = any(t[2] in ("NOUN", "PROPN") and (RB.case_of(toks, t[0]) or t[0] == root[0]) for t in toks)
    return ["nx=1|neg=%d" % neg, "nx=1|neg=%d|own=%d" % (neg, own), "nxroot=" + root[1], "nxpos=" + root[2]]


def around_feats(shapes, marks):
    """2 回目の読みに足す手がかり: 周りの句の札（1 回目の読み。教える時は教えた札）。
    shapes = [(語の並び, 句の並び, 手がかり)]（文ごと）。marks = [{句の頭: 札}]（文ごと）。→ 文ごとの、句ごとの足す手がかり。
    足す物: 掛かる先の句の札、同じ語に掛かる句の札、自分に掛かる句の札、行のほかの句に 物・場所（無い場所を含む）が在るか。"""
    out = []
    flat = [(k, h, lab) for k, m in enumerate(marks) for h, lab in m.items()]
    for k, (toks, phs, feats) in enumerate(shapes):
        rows = []
        for ph, f in zip(phs, feats):
            h = toks[ph["頭"] - 1]
            p = next(x for x in f if x.startswith("p="))[2:]
            others = [lab for kk, hh, lab in flat if (kk, hh) != (k, ph["頭"])]
            g = marks[k].get(h[3], "–") if h[3] and h[3] != h[0] else "根"
            sib = sorted({marks[k][x["頭"]] for x in phs if x["頭"] != ph["頭"] and toks[x["頭"] - 1][3] == h[3] and h[3] and h[3] != h[0]})
            kid = sorted({marks[k][x["頭"]] for x in phs if toks[x["頭"] - 1][3] == h[0] and x["頭"] != ph["頭"]})
            anyp, anyt = int(any(x in (PLACE, NOPLACE) for x in others)), int(THING in others)
            a = ["c:g=" + g, "c:any=%d|%d" % (anyp, anyt), "p|c:g=%s|%s" % (p, g), "p|c:any=%s|%d|%d" % (p, anyp, anyt)]
            a += ["c:sib=" + x for x in sib] + ["p|c:sib=%s|%s" % (p, x) for x in sib]
            a += ["c:kid=" + x for x in kid] + ["p|c:kid=%s|%s" % (p, x) for x in kid]
            rows.append(a)
        out.append(rows)
    return out


def fill_place(items):
    """物の札が付いたのに、場所の札（場所・無い場所）が 1 つも無い行の読み直し。items = [{札, 票, 品詞, 述語の札}]（行の中の句、並びの順）。
    物の場所を言う行には場所が在るはずなので、他 と読んだ句のうち、場所の票が一番高い句（場所の票 − 他の票 が最大。同じなら後ろの句）を、場所と読み直す。
    述語として 有・無・取 の札が付いた語（「空っぽだった」「勘違いだ」）は選ばない。
    → 読み直した句の番号（読み直さなければ None）。しきい値は無い。"""
    if not any(x["札"] == THING for x in items) or any(x["札"] in (PLACE, NOPLACE) for x in items):
        return None
    cand = [(x["票"][PLACE] - x["票"][OTHER], i) for i, x in enumerate(items)
            if x["札"] == OTHER and x["品詞"] != "PRON" and x["票"] and not x.get("述語の札")]
    if not cand:
        return None
    i = max(cand)[1]
    items[i]["札"] = PLACE
    return i


def act_of(pred_labels, np_labels):
    """述語の札と句の札 → 行い。取 > （有 で、無が無いか、在ると言った場所が在る）> 無 > 他。"""
    if BACK in pred_labels:
        return TAKE_BACK
    if DID in pred_labels and (NONE_THERE not in pred_labels or PLACE in np_labels):
        return SAW
    if NONE_THERE in pred_labels:
        return GONE
    return OTHER


# ---- 読む ----

class Reader:
    """parse = 解析の口（文, sents=True → 文ごとの語の並び）。boards = {句: 票の板, 行い: 票の板}。role_board = 語の役の板（無くても動く）。"""

    def __init__(self, parse, boards=None, role_board=None):
        self.parse, self.boards, self.role_board = parse, boards, role_board

    def shapes(self, text):
        """発話 → [(語の並び, 句の並び, 句ごとの手がかり)]（文ごと）。"""
        out = []
        for piece in split_sents(text):
            toks = repair(self.parse(piece))
            if not toks:
                continue
            phs = phrases(toks)
            out.append((toks, phs, [phrase_feats(toks, ph, phs, self.role_board) for ph in phs]))
        for k, (toks, phs, feats) in enumerate(out):                # 次の文の形（「机を見てきた。無かった」の後ろの文を、前の文の句に知らせる）
            nxt = out[k + 1][0] if k + 1 < len(out) else None
            add = next_feats(nxt)
            for ph, f in zip(phs, feats):
                p = next(x for x in f if x.startswith("p="))[2:]
                f += add
                f += ["p|%s|%s" % (p, x) for x in add[:2]]
        return out

    def read_line(self, line):
        """1 行 → {話者, 発話, 句: [{句, 鍵, 札, 文, 頭, 品詞}], 述語: [{語, 札, 文, 頭}], 行い}。"""
        who, text = split_line(line)
        rows, preds = [], []
        shapes = self.shapes(text)
        for k, (toks, phs, feats) in enumerate(shapes):
            for ph, f in zip(phs, feats):
                lab, votes = self.label(ph, f)
                rows.append(dict(句=ph["句"], 鍵=ph["鍵"], 札=lab, 票=votes, 文=k, 頭=ph["頭"], 品詞=ph["品詞"], 頭の語=ph["頭の語"],
                                 掛かる先=toks[ph["頭"] - 1][3], 読み直し=False))
        if "句2" in self.boards:                                      # 2 回目の読み: 周りの句の札を手がかりに足して、読み直す
            for r in rows:
                r["一回目"] = r["札"]
            for _ in range(AROUND_TIMES):                             # 札が動かなくなるまで（多くて AROUND_TIMES 回）
                marks = [{r["頭"]: r["札"] for r in rows if r["文"] == k} for k in range(len(shapes))]
                extra = around_feats(shapes, marks)
                at, moved = 0, False
                for k, (toks, phs, feats) in enumerate(shapes):
                    for ph, f, a in zip(phs, feats, extra[k]):
                        if ph["品詞"] != "PRON":
                            lab, votes = TL.read(self.boards["句2"], f + a)
                            moved |= lab != rows[at]["札"]
                            rows[at]["札"], rows[at]["票"] = lab, votes
                        at += 1
                if not moved:
                    break
        preds = self.read_preds(shapes, rows)
        if any(r["札"] == THING for r in rows) and not any(r["札"] in (PLACE, NOPLACE) for r in rows):
            hot = {(p["文"], p["頭"]) for p in preds if p["札"] != OTHER}
            for r in rows:
                r["述語の札"] = (r["文"], r["頭"]) in hot
            again = fill_place(rows)
            if again is not None:
                rows[again]["読み直し"] = True
                preds = self.read_preds(shapes, rows)
        act = act_of([p["札"] for p in preds], [r["札"] for r in rows])
        return dict(話者=who, 発話=text, 句=rows, 述語=preds, 行い=act)

    def read_preds(self, shapes, rows):
        """述語の札（句の札を手がかりに使う）。"""
        preds = []
        for k, (toks, phs, feats) in enumerate(shapes):
            mark = {r["頭"]: r["札"] for r in rows if r["文"] == k}
            for i in predicates(toks):
                lab, votes = TL.read(self.boards["述語"], pred_feats(toks, i, mark, self.role_board))
                preds.append(dict(語=toks[i - 1][5], 見出し語=toks[i - 1][1], 札=lab, 票=votes, 文=k, 頭=i))
        return preds

    def label(self, ph, feats):
        """句の札。代名詞の句は、いつも 他（板に掛けない）。"""
        if ph["品詞"] == "PRON":
            return OTHER, {}
        return TL.read(self.boards["句"], feats)

    def read_question(self, text):
        """問い → {場所の問い, 物: {句, 鍵} か None}。「どこ」が無ければ場所の問いでない。"""
        where, things = False, []
        for toks, phs, feats in self.shapes(text):
            for ph, f in zip(phs, feats):
                if ph["頭の語"] in WHERE:
                    where = True
                elif ph["品詞"] != "PRON":
                    lab, votes = self.label(ph, f)
                    things.append((lab != THING, len(things), dict(句=ph["句"], 鍵=ph["鍵"])))
        things.sort(key=lambda x: x[:2])
        return dict(場所の問い=where, 物=things[0][2] if things else None)


def load_boards(path=BOARDS):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def make(parse=None, boards=None, role_board=None):
    """既定の読み手。parse が無ければ解析の口（GiNZA）。boards が無ければ assets/loop2/boards.json。"""
    if parse is None:
        import kotoyui_parser as KP
        parse = KP.make()
    if boards is None:
        boards = load_boards()
    if role_board is None and os.path.exists(ROLE_BOARD):
        role_board = RB.load(ROLE_BOARD)
    return Reader(parse, boards, role_board)
