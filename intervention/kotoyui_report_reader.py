"""報告の読み v0.4（完成の道。docs/completion_track.md の 4 節と 道 8・道 10）。小さな認知循環 v0.2 の「読む」の部品。

ねらい: 会話の 1 行から、「誰が、何が、どこに在ると言ったか（在ると言ったか、無いと言ったか）」と、
  「その行の述語が、自分で見た・した事か、無いと言う事か、自分の話を引っ込める事か」を読む。決まりを書き並べず、教えた例から学んだ板（票の板）で読む。
読む順:
  1. 行を「話者」と「発話」に分ける（話者「発話」の形。形が違えば話者なし）。発話を文に分け（。！？）、文ごとに解析の口に掛ける。
     解析の口の読み違いのうち、形から分かる物は直す（repair の 6 つ）。
  2. 名詞の句を切り出す。句 = 名詞と、それに「の」で掛かる名詞・数・複合の前の語・1 語の形容の語。代名詞は句の中身に入れない。
  3. 句ごとに手がかりを作り、句の板で札を読む: 場所（在ると言った場所）/ 無い場所（無いと言った場所）/ 物（場所を言われている物）/ 他。
  4. 2 回目の読み: 周りの句の札（掛かる先の句・同じ語に掛かる句・行のほかの句に物や場所が在るか）を手がかりに足して、句 2 の板で読み直す。
     読み直しは 1 回だけ（周りの札は、3 の読みのまま使う）。v0.2 は、札が動かなくなるまで 3 回まで繰り返していたが、2 つの読みの間を行ったり来たりして
     落ち着かない行が在り（開いた 8 束の 687 行のうち 23 行）、最後の札が、止めた回の偶数・奇数で決まっていた（道 8）。
     期待（v0.4、道 10）: 聞き手が場所の返事を待っている時（核が、聞き返しの後だけ、割れている場所の名と、聞き返している物の名を渡す）は、
     待っている場所の名に当たる句を、物 とは読まない（物 と読んだ時は、他・場所・無い場所 のうち、票の一番高い札に替える。聞き返している物の名に当たる句は替えない）。
  5. 述語の候補（動詞・形容詞・述語に成っている名詞。「て」の後ろの補いの動詞は前の語にまとめる）ごとに手がかりを作り、述語の板で札を読む:
     有（話し手が自分で見た・した、済んだ事）/ 無（無いと言う）/ 取（自分の話を引っ込める語）/ 他。
  6. 読み直し（3 つ。どれも、教えた例の形と合わない読みを、形から直す）:
     同じ語に、句の札と述語の札の両方が付いた時は、票の差が大きい方だけを残す。
     物の札が付いたのに、場所の札が 1 つも無い行では、他 と読んだ句のうち、場所の票が一番高い句を場所と読む（fill_place）。
     無い場所 の札が付いたのに、行に打ち消しの言い方が 1 つも無く、無 の述語も無い時は、場所 と読み直す（無いと言うには、打ち消しが要る）。
  7. 行い（行ごとのまとめ。確かめに使う）: 取 > 有 > 無 > 他（act_of）。
  8. 問いは、「どこ」が在れば場所の問い。問いの物 = 「どこ」でない名詞の句（物の札が付いた句を先に取る）。
手がかり（板に渡す文字列）: 句 = 付いた助詞、掛かる先の語と品詞、掛かり方、打ち消し、問いの形、掛かる先の先、並んだ句の助詞、語の役の板の読み、句の頭の語と漢字、次の文の形。
  語は、読み（平仮名）で渡す（v0.4、道 10。_w）: 動詞・形容詞・助動詞は見出し語の読み、ほかの語は表の形の読み。漢字で書いた語と、かなで書いた語を、同じ手がかりにする為
  （「覗いたら」と「のぞいたら」）。解析の口が読みの欄を持たない時は、今まで通り見出し語。語の役の板を引く時と、手で置いた一覧と比べる時は、見出し語のまま。
  述語 = 語と品詞、済んだ形（た）、打ち消し、付いた助動詞や助詞、掛かる先、主の人（話し手・相手・ほかの人）、札の付いた句を取るか、「〜のは X だ」の形、語の役の板の席の読み、
         掛かる先を根までたどった語（「入れたのは確かだと思う」の 思う）、自分に掛かる節（「見たけど、無い」の 見た。その語、済んだ形か、つなぐ助詞、席の読み）。
  行の全体（句にも述語にも足す。line_cues）= 出だしの短い切れ端（「あ、」「すみません、」）、短い文（「ごめん」）、文の数、初めの文が問いで後ろに文が続く形、行のどこかに打ち消しが在るか。
  打ち消し = その語に助動詞「ない・ぬ・ん」が付く、または語が形容詞「無い・ない」。板に渡す手がかりの 1 つで、これだけで札は決めない（6 の読み直しの 3 つ目だけは、打ち消しが無い事を見る）。
教えた例の形（tools/kotoyui_loop2_teach.py が読む）: 「行い<TAB>話者「…{物}…[場所]…(無い場所)…〈有〉…《無》…【取】…」」。印の無い句と述語は 他。
句の鍵: 中身の語（片仮名は平仮名に寄せる）の集まり。場所どうし・物どうしは、片方の中身がもう片方に全部含まれれば同じと読む（「棚」と「玄関の棚」。same）。
  物の名の縮めた言い方（核が、物の札の付いた句と問いの物にだけ使う）: 語の少ない方の語が、どれも、多い方のどれかの語の頭か尾に在る（「札」と「下足札の束」。akin）。
  表の形の頭か尾が同じ（語の切り方を誤った「ゴムべらなら」。akin_text）。
  場所の名（核が、中身の語で当たらなかった時にだけ使う。v0.4）: 表の形の片方が、もう片方の中に在る（語の切り方が行ごとに違った「掃除用具入れ」。inside_text）。
手で置いた値: 句に入れる掛かり方（の・複合・数・1 語の形容）、打ち消しの語 3 つと形容詞 2 つ、補いの動詞の一覧（HELPERS）、中身を持たない名詞の一覧（FORMAL）、
  話し手・相手を指す語の一覧（ME・YOU）、手がかりの作り方、問いの語（WHERE）、2 回目の読みを 1 回だけにする事、
  解析の直しの 6 つ（動詞の見出し語の終わりの字 U_ROW、文をつなぐ助詞 JOINS を含む）、行の全体の手がかりの長さ（出だしは 3 語まで、短い文は 2 語まで、文の数は 3 で頭打ち）、
  6 の読み直しの 3 つ、縮めた言い方の決まり（akin、akin_text、inside_text の「短い方は 2 字以上」）、読みで渡す語の決め方（_w、_ws）、期待の読み直し。札を決めるしきい値は無い。
乱数なし。
"""
from __future__ import annotations

import json
import os

import kotoyui_role_board as RB
import kotoyui_tally as TL

VERSION = "報告の読み v0.4"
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
U_ROW = "うくぐすつづぬふぶぷむゆる"                                  # 動詞の見出し語の終わりの字
JOINS = ("けど", "けれど", "けれども", "が", "のに", "ので", "から", "し", "ものの")   # 文をつなぐ助詞（この後ろの「無い」は、別の述語）
NP_LABELS = ("他", "物", "場所", "無い場所")
PRED_LABELS = ("他", "有", "無", "取")
ACT_LABELS = ("他", "有った", "無かった", "取り下げ")
PLACE, NOPLACE, THING, OTHER = "場所", "無い場所", "物", "他"
DID, NONE_THERE, BACK = "有", "無", "取"
SAW, GONE, TAKE_BACK = "有った", "無かった", "取り下げ"
MARKS = {"{": ("}", THING), "[": ("]", PLACE), "(": (")", NOPLACE), "〈": ("〉", DID), "《": ("》", NONE_THERE), "【": ("】", BACK)}
TE = ("て", "で")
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


def _kk(s):
    """漢字か片仮名を含むか。"""
    return any("\u4e00" <= c <= "\u9fff" or "ァ" <= c <= "ヶ" for c in s)


def repair(toks):
    """解析の直し（解析の口の読み違いのうち、形から分かる物だけ）。
    1. 動詞・形容詞と付いた語のうち、見出し語が平仮名で終わらず、「する」の類も付いていない物は、名詞として読む（「戸棚って」「充電器なくした」）。
       動詞と付いた語のうち、見出し語が表の形と同じで、う段で終わらない物も、名詞として読む（「伝票ばさみ、」の「ばさみ」）。
    2. 文の頭の、読点の前の語が、副詞・感動詞と付いていて、漢字か片仮名を含む時は、名詞として読む（「ビニール傘、ベランダに干してある」「受付、今確かめてきた」）。
    3. 「X の Y」で、X が Y でない語に掛かっている時は、Y に掛け直す（「今二階の押し入れ開けたよ」の「二階」）。Y が中身を持たない名詞の時は直さない。
    4. 「見たけど無いよ」の様に、つなぐ助詞（けど・が・のに など）の後ろの「無い・ない」が、前の動詞の助動詞に取られた時は、前の動詞を従える述語として読み直す。
       「無い・ない」が助動詞と付いたまま、文の根や節の頭に立っている時も、形容詞（述語）として読む。形容詞の「ない」は、「無い」と同じ語として読む。
    5. 名詞の見出し語が表の形と違う時は、表の形で読む（「はかり」が はかる、「引き出し」が 引き出す に成る事が在り、同じ物や場所の名が、行ごとに別の鍵に成った）。
    6. 動詞の、う段で終わらない形（連用形）や、1 で名詞と読んだ語が、すぐ後ろの名詞に掛かっている時は、複合の前の語として読む（「奥の研ぎ｜場」。
       連用形がそのまま名詞を飾る事は無いので、名前の一部である）。"""
    out = [list(t) for t in toks]
    stems = set()                                                    # 1 で名詞と読んだ語（元は動詞・形容詞）
    for t in out:
        if t[2] in ("VERB", "ADJ") and t[1] and not _hira(t[1][-1]) and t[1] == t[5]:
            if not any(k[3] == t[0] and k[4] in ("aux", "fixed") and k[1] in SURU for k in out):
                t[2] = "NOUN"
                stems.add(t[0])
        elif t[2] == "VERB" and t[1] and t[1] == t[5] and t[1][-1] not in U_ROW:
            t[2] = "NOUN"
            stems.add(t[0])
    for t, y in zip(out, out[1:]):
        if y[2] in ("NOUN", "PROPN") and t[3] == y[0] and (t[0] in stems or (t[2] == "VERB" and t[5] and t[5] != t[1] and t[5][-1] not in U_ROW)):
            t[2], t[4] = "NOUN", "compound"
    if len(out) > 1 and out[0][2] in ("ADV", "INTJ") and out[1][5] in ("、", ",", "，") and _kk(out[0][1]):
        out[0][2] = "NOUN"
    for i, t in enumerate(out):
        if t[2] in ("NOUN", "PROPN", "NUM") and i + 2 < len(out):
            no, y = out[i + 1], out[i + 2]
            if no[5] == "の" and no[2] == "ADP" and no[3] == t[0] and y[2] in ("NOUN", "PROPN") and y[1] not in FORMAL and t[3] != y[0] and y[3] != t[0]:
                t[3], t[4] = y[0], "nmod"
    for t in out:
        if t[1] in NEG_ADJ and t[4] == "aux" and t[2] in ("AUX", "ADJ") and t[3] and t[3] < t[0]:
            h = out[t[3] - 1]
            if any(c[3] == h[0] and c[4] == "mark" and c[5] in JOINS and h[0] < c[0] < t[0] for c in out):
                root = not h[3] or h[3] == h[0]
                t[2], t[3], t[4] = "ADJ", (0 if root else h[3]), ("ROOT" if root else h[4])
                h[3], h[4] = t[0], "advcl"
                for x in out:
                    if x[3] == h[0] and x[0] > t[0]:
                        x[3] = t[0]
        elif t[1] in NEG_ADJ and t[2] == "AUX" and t[4] not in ("aux", "fixed", "cop"):
            t[2] = "ADJ"
    for t in out:
        if t[2] == "ADJ" and t[1] in NEG_ADJ:
            t[1] = NEG_ADJ[0]
        elif t[2] in ("NOUN", "PROPN") and t[1] != t[5] and t[5]:
            t[1] = t[5]
    return [tuple(t) for t in out]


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
    if head is not None and head[2] in ("NOUN", "PROPN") and head[1] not in FORMAL and t[2] in ("NOUN", "PROPN", "NUM"):
        return head[0] == t[0] + 1 and not kids[t[0]]                # 助詞なしで、すぐ後ろの名詞に掛かる語（「茶｜箪笥」「伝票｜ばさみ」）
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


def akin(a, b):
    """物の名どうしが、縮めた言い方の間柄か: 語の少ない方の中身の語が、どれも、多い方のどれかの語の頭か尾に在る
    （「札」と「下足札の束」、「フォークの鍵」と「フォークリフトの鍵」、「竿のケース」と「釣り竿のケース」）。"""
    a, b = sorted(set(a)), sorted(set(b))
    if not a or not b:
        return False

    def inside(small, big):
        return all(any(y.startswith(x) or y.endswith(x) for y in big) for x in small)
    if len(a) == len(b):
        return inside(a, b) or inside(b, a)
    return inside(a, b) if len(a) < len(b) else inside(b, a)


def akin_text(a, b):
    """物の名どうし（表の形）が、片方がもう片方の頭か尾に在る間柄か（「ゴムべら」と、語の切り方を誤った「ゴムべらなら」）。短い方は 2 字以上。"""
    a, b = fold(a), fold(b)
    if len(a) > len(b):
        a, b = b, a
    return len(a) >= 2 and a != b and (b.startswith(a) or b.endswith(a))


def inside_text(a, b):
    """場所の名どうし（表の形）が、片方がもう片方の中に在る間柄か（「トイレの掃除用具入れ」と、語の切り方が変わって出た「掃除用」）。短い方は 2 字以上。"""
    a, b = fold(a), fold(b)
    if len(a) > len(b):
        a, b = b, a
    return len(a) >= 2 and a in b


# ---- 手がかり ----

def line_cues(sents):
    """行の全体の手がかり（句にも述語にも足す）。sents = 文ごとの語の並び。
    出だしの短い切れ端（「あ、」「すみません、」「いや、」。読点までが 3 語以下）、短い文（2 語以下。「ごめん」「勘違いだ」）、文の数、
    初めの文が問いで後ろに文が続く形（相手の言った事を問い返す形）、行のどこかに打ち消しが在るか。"""
    f = []
    words = [[t for t in toks if t[2] != "PUNCT"] for toks in sents]
    if sents:
        first, head = sents[0], []
        for t in first:
            if t[2] == "PUNCT":
                break
            head.append(t)
        cut = len(head) < len(first) and first[len(head)][5] in ("、", ",", "，")
        if cut and 0 < len(head) <= 3 and len(head) < len(words[0]):
            f.append("op=" + "".join(_ws(t) for t in head))
    for ws in words:
        if 0 < len(ws) <= 2 and len(sents) > 1:
            f.append("ss=" + "".join(_ws(t) for t in ws))
    f.append("ns=%d" % min(3, len(sents)))
    if len(sents) > 1 and asking(sents[0]):
        f.append("q1=1")
    f.append("neg=%d" % line_neg(sents))
    return f


def line_neg(sents):
    """行のどこかに、打ち消しの言い方が在るか（助動詞「ない・ぬ・ん」が付いた語、形容詞「無い・ない」）。sents = 文ごとの語の並び。"""
    for toks in sents:
        kids = _kids(toks)
        if any(negated(toks, kids, t[0]) for t in toks):
            return True
    return False


def _w(t):
    """板に渡す語の形。解析の口が読みの欄を持てば、読み（動詞・形容詞・助動詞は見出し語の読み、ほかは表の形の読み）。無ければ見出し語。
    漢字で書いた語と、かなで書いた語を、同じ手がかりにする為（道 10。「覗いたら」と「のぞいたら」、「鞄」と「かばん」）。
    語の役の板を引く時と、手で置いた一覧（打ち消し、補いの動詞 など）と比べる時は、見出し語のまま使う。"""
    if len(t) < 8:
        return t[1]
    return (t[7] if t[2] in ("VERB", "ADJ", "AUX") else t[6]) or t[1]


def _ws(t):
    """表の形（板に渡す）。読みの欄が在れば、表の形の読み（「済みません」と「すみません」）。"""
    return (t[6] if len(t) > 6 else None) or t[5]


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
    gl, gp = (_w(g), g[2]) if g is not None else ("ROOT", "ROOT")
    graw = g[1] if g is not None else "ROOT"                          # 語の役の板は、見出し語で引く
    f = ["p=" + p, "dep=" + h[4], "g=" + gl, "gpos=" + gp, "p|g=" + p + "|" + gl, "p|gpos=" + p + "|" + gp,
         "neg=%d" % neg, "p|neg=%s|%d" % (p, neg), "g|neg=%s|%d" % (gl, neg), "ask=%d" % ask, "neg|ask=%d|%d" % (neg, ask),
         "p|neg|ask=%s|%d|%d" % (p, neg, ask), "pos=" + h[2], "n=" + _w(h), "pred=%d" % is_pred, "rneg=%d" % rneg,
         "p|rneg=%s|%d" % (p, rneg), "p|g|neg=%s|%s|%d" % (p, gl, neg)]
    f += ["c=" + c for c in cases]
    f.append("nl=" + h[1][-1])
    f += ["k=" + c for c in _kanji(h[1])]
    if cop:
        f.append("cop=" + cop[0][1])
    if gg is not None:
        f += ["gg=" + _w(gg), "gdep=" + g[4], "p|gg=" + p + "|" + _w(gg)]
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
        seat = (RB.COP, "") if is_pred else (RB.seat_case(cases), graw)
        sr = RB.seat_role(role_board, seat)
        f += ["nr=" + _role_top(nr), "sr=" + _role_top(sr), "nr|p=" + _role_top(nr) + "|" + p, "nr|sr=" + _role_top(nr) + "|" + _role_top(sr)]
        if g is not None and not is_pred:                          # 掛かる先の語が、「に」「で」の席に何を取る語か
            f += ["g%s=%s" % (c, _role_top(RB.seat_role(role_board, (c, graw)))) for c in ("に", "で")]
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


def pred_feats(toks, i, mark, role_board=None, cues=()):
    """述語 1 つの手がかり。mark = {句の頭の番号: 句の札}（同じ文の中）。cues = 行の全体の手がかり（line_cues）。"""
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
    gl = _w(head) if head is not None else "ROOT"
    lw = _w(t)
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
                advs.append(_w(k))
            if k[2] in NOMINAL and k[4] in ("nsubj", "obl", "obj", "nmod", "dislocated", "advcl"):
                pc = "".join(RB.case_of(toks, k[0])) or "φ"
                args.append((pc, _w(k)))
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
            advs.append("掛:" + _w(k))
    cls = "場" if any(x in (PLACE, NOPLACE) for x in labs) else "–"
    sub = "".join(sorted(set(who))) or "φ"
    ask = asking(toks)
    is_root = not t[3] or t[3] == t[0] or (chain and (not last[3] or last[3] == last[0]))
    f = ["l=" + lw, "pos=" + t[2], "past=%d" % past, "neg=%d" % neg, "tara=%d" % tara, "ask=%d" % ask, "root=%d" % bool(is_root),
         "g=" + gl, "gdep=" + gdep, "nomi=%d" % nomi, "sub=" + sub, "cls=" + cls,
         "l|pn=%s|%d|%d" % (lw, past, neg), "l|g=%s|%s" % (lw, gl), "l|sub=%s|%s" % (lw, sub),
         "pn|g=%d|%d|%s" % (past, neg, gl), "pos|pn=%s|%d|%d" % (t[2], past, neg), "pos|pn|g=%s|%d|%d|%s" % (t[2], past, neg, gl),
         "cls|pn=%s|%d|%d" % (cls, past, neg), "cls|pn|g=%s|%d|%d|%s" % (cls, past, neg, gl), "cls|pn|sub=%s|%d|%d|%s" % (cls, past, neg, sub),
         "pn|ask=%d|%d|%d" % (past, neg, ask), "nomi|g=%d|%s" % (nomi, gl), "pos|sub=%s|%s" % (t[2], sub),
         "l|neg=%s|%d" % (lw, neg), "l|past=%s|%d" % (lw, past), "gdep|pn=%s|%d|%d" % (gdep, past, neg), "l|gdep=%s|%s" % (lw, gdep)]
    f += ["gpast=%d" % gpast, "rel=%d" % rel, "pn|gpast|gdep=%d|%d|%d|%s" % (past, neg, gpast, gdep), "pn|rel=%d|%d|%d" % (past, neg, rel),
          "cls|pn|rel=%s|%d|%d|%d" % (cls, past, neg, rel), "l|rel=%s|%d" % (lw, rel)]
    if gper:
        f += ["gper=" + gper, "nomi|gper=%d|%s" % (nomi, gper)]
    f += ["x=" + x for x in aux] + ["l|x=%s|%s" % (lw, x) for x in aux] + ["pn|x=%d|%d|%s" % (past, neg, x) for x in aux]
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
    ups, a, seen = [], head, set(group)                           # 掛かる先を、根まで順にたどった語（「入れたのは確かだと思う」の 思う）
    while a is not None and a[0] not in seen:
        ups.append(_w(a))
        seen.add(a[0])
        a = toks[a[3] - 1] if a[3] and a[3] != a[0] else None
    f += ["up=" + x for x in ups] + ["pn|up=%d|%d|%s" % (past, neg, x) for x in ups]
    f += ["L:" + c for c in cues] + ["pn|L:%d|%d|%s" % (past, neg, c) for c in cues if not c.startswith("ns=")]
    for k in kids[i]:                                             # 自分に掛かる節（「見たけど、無い」の 見た）: その述語の語、済んだ形か、つなぐ助詞、席の読み
        if k[4] == "advcl" and k[2] in ("VERB", "ADJ") and k[0] not in group:
            joins = [x[5] for x in kids[k[0]] if x[4] == "mark" and x[5] in JOINS + TE + ("たら", "と")]
            done = any(x[4] in ("aux", "mark") and x[5] in ("た", "だ", "たら") for x in kids[k[0]])
            f += ["dn=" + _w(k), "dn|pn=%s|%d|%d" % (_w(k), past, neg), "dnp|pn=%d|%d|%d" % (done, past, neg)]
            f += ["dnm=" + m for m in joins] + ["dnm|pn=%s|%d|%d" % (m, past, neg) for m in joins]
            if role_board is not None:
                dsig = "".join(c + _role_top(RB.seat_role(role_board, (c, k[1]))) for c in ("に", "で", "を", "が"))
                f += ["dnsig=" + dsig, "dnsig|pn=%s|%d|%d" % (dsig, past, neg)]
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
    return ["nx=1|neg=%d" % neg, "nx=1|neg=%d|own=%d" % (neg, own), "nxroot=" + _w(root), "nxpos=" + root[2]]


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
        cues = line_cues([toks for toks, _, _ in out])             # 行の全体の手がかり
        for toks, phs, feats in out:
            for f in feats:
                f += ["L:" + c for c in cues]
        return out

    def read_line(self, line, places=(), thing=None):
        """1 行 → {話者, 発話, 句: [{句, 鍵, 札, 文, 頭, 品詞}], 述語: [{語, 札, 文, 頭}], 行い, 問い: [文ごとの、問いの形か]}。
        places = 聞き手が今待っている場所の名（中身の語の並びの並び。核が、聞き返しの後だけ渡す）。thing = 聞き返している物の名（中身の語の並び）。"""
        who, text = split_line(line)
        shapes = self.shapes(text)
        rows, preds = self.read_shapes(shapes, places, thing)
        act = act_of([p["札"] for p in preds], [r["札"] for r in rows])
        return dict(話者=who, 発話=text, 句=rows, 述語=preds, 行い=act, 問い=[asking(toks) for toks, _, _ in shapes])

    def read_shapes(self, shapes, places=(), thing=None):
        """行の形（shapes の戻り）→ (句の読み, 述語の読み)。読む順は、この部品の頭の説明の 3〜6。places と thing は read_line と同じ。"""
        rows = []
        for k, (toks, phs, feats) in enumerate(shapes):
            for ph, f in zip(phs, feats):
                lab, votes = self.label(ph, f)
                rows.append(dict(句=ph["句"], 鍵=ph["鍵"], 札=lab, 票=votes, 文=k, 頭=ph["頭"], 品詞=ph["品詞"], 頭の語=ph["頭の語"],
                                 掛かる先=toks[ph["頭"] - 1][3], 読み直し=False))
        if "句2" in self.boards:                                      # 2 回目の読み: 周りの句の札を手がかりに足して、1 回だけ読み直す
            for r in rows:
                r["一回目"] = r["札"]
            marks = [{r["頭"]: r["札"] for r in rows if r["文"] == k} for k in range(len(shapes))]
            extra = around_feats(shapes, marks)                       # 周りの札は、1 回目の読みのまま使う（読み直しは 1 回だけ。繰り返さない）
            at = 0
            for k, (toks, phs, feats) in enumerate(shapes):
                for ph, f, a in zip(phs, feats, extra[k]):
                    if ph["品詞"] != "PRON":
                        rows[at]["札"], rows[at]["票"] = TL.read(self.boards["句2"], f + a)
                    at += 1
        for r in rows:                                                # 期待: 待っている場所の名に当たる句は、物 とは読まない（聞き返している物の名に当たる句は別）
            if r["札"] == THING and any(same(r["鍵"], k) for k in places) and not (thing and same(thing, r["鍵"])):
                r["札"], r["読み直し"] = max((OTHER, PLACE, NOPLACE), key=lambda x: r["票"].get(x, 0.0)), True
        cues = line_cues([toks for toks, _, _ in shapes])
        preds = self.read_preds(shapes, rows, cues)
        clash = False                                                 # 同じ語に、句の札と述語の札の両方が付いた: 票の差が大きい方だけを残す（教えた例では、1 つの語に付く札は 1 つ）
        at = {(p["文"], p["頭"]): p for p in preds if p["札"] != OTHER}
        for r in rows:
            p = at.get((r["文"], r["頭"]))
            if p is not None and r["札"] != OTHER and r["票"]:
                if p["票"][p["札"]] - p["票"][OTHER] >= r["票"][r["札"]] - r["票"][OTHER]:
                    r["札"], r["読み直し"], clash = OTHER, True, True
                else:
                    p["札"] = OTHER
        if clash:
            preds = self.read_preds(shapes, rows, cues)
        if any(r["札"] == THING for r in rows) and not any(r["札"] in (PLACE, NOPLACE) for r in rows):
            hot = {(p["文"], p["頭"]) for p in preds if p["札"] != OTHER}
            for r in rows:
                r["述語の札"] = (r["文"], r["頭"]) in hot
            again = fill_place(rows)
            if again is not None:
                rows[again]["読み直し"] = True
                preds = self.read_preds(shapes, rows, cues)
        # 無い場所 の札は、行に打ち消しが 1 つも無く、無 の述語も無ければ、場所 と読み直す（無いと言うには、打ち消しの言い方が要る）
        if any(r["札"] == NOPLACE for r in rows) and not any(p["札"] == NONE_THERE for p in preds) and not line_neg([toks for toks, _, _ in shapes]):
            for r in rows:
                if r["札"] == NOPLACE:
                    r["札"], r["読み直し"] = PLACE, True
            preds = self.read_preds(shapes, rows, cues)
        return rows, preds

    def read_preds(self, shapes, rows, cues=()):
        """述語の札（句の札と、行の全体の手がかりを使う）。"""
        preds = []
        for k, (toks, phs, feats) in enumerate(shapes):
            mark = {r["頭"]: r["札"] for r in rows if r["文"] == k}
            for i in predicates(toks):
                lab, votes = TL.read(self.boards["述語"], pred_feats(toks, i, mark, self.role_board, cues))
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


def make_parse():
    """この読み手の、既定の解析の口（解析の口の部品の、既定の中身）。"""
    import kotoyui_parser as KP
    return KP.make(KP.YOMI)


def make(parse=None, boards=None, role_board=None):
    """既定の読み手。parse が無ければ解析の口（GiNZA）。boards が無ければ assets/loop2/boards.json。"""
    if parse is None:
        parse = make_parse()
    if boards is None:
        boards = load_boards()
    if role_board is None and os.path.exists(ROLE_BOARD):
        role_board = RB.load(ROLE_BOARD)
    return Reader(parse, boards, role_board)
