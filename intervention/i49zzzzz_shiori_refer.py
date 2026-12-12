"""栞・指示の読み出し v0.2（掲示板 #601・#603・#605・#606、小さな読み出し。試験部品）。

指示の語（DEMS）が付いた名詞が、先に出たどの言及を指すかを、原文の位置で返す。
決まり（測る前に固定）:
  1. 指示の語が限定（DET）で付いた名詞を「指す側」とする。
  2. 候補 = 指す側より前（前の行、または同じ行の前の位置）に出た、同じ句（複合を前に付けた原形）の名詞の言及すべて。
  3. 候補が 1 つなら 決定（理由: 候補が 1 つ）。0 なら 保留（候補なし）。2 つ以上なら 保留（候補が複数）で、候補を全部返す。
     絞り込みはしない（指差し・色・容器・発話の向きなどは読まない）。
  4. 対照「直前」: 候補が 1 つ以上なら、いつも原文で最も近い候補を選ぶ。保留は候補なしの時だけ。
  5. 指す側が引用の中かどうかは調べない（未検証と記す）。
  6. 方式「指差し」（v0.2、#606）: 取り出し・選択・保留を次のとおりにする。
     取り出し: 候補ごとに「在る所」= その候補が名詞として付く述語の行に、場所の助詞（PLACE）で付いた別の名詞。
           「指差しの対象」= 指す側と同じ行に在る、原形が指差しの動詞（POINT）の述語の行に、目的語の助詞（OBJ）で付いた名詞。
           名詞は「表示」（掛かる形容の語と、「の」で掛かる名詞を前に付けた句）で比べる。
     選択: 指差しの対象が在る時、在る所の表示が指差しの対象の表示と同じ候補だけを残す。残りが 1 つなら 決定。
           同じ行に別の器が言及されただけ（指差しの動詞の目的語でない）では、選ぶ手掛かりにしない。
     保留: 指差しの対象が在って、残りが 0（指差しの対象に候補なし）か 2 つ以上（候補が複数）。
           指差しの対象が無い時は、決まり 3 のまま（候補が 1 つなら決定、複数なら保留）。
     候補ごとに、在る所・指差しの対象・一致したかを、原文の位置付きで返す。
知っている弱点（直していない）: 言及の数を個体の数の代わりに使っている。1 つの言及が 2 つ以上の個体を指す文では、決定と誤る。
切り替え ALONE（327 節、掲示板 #784〜#786。既定は切。切の時の出力は変わらない。観測だけ、回答・保存・経験に未接続）:
  入の時、単独の代名詞（UPOS が PRON、原形が ALONE_PRONS）も「指す側」とする。候補 = それより前（前の行、または同じ行の
  前の位置）に出た名詞の言及すべて（句を問わない。話者の名などが混ざっても除かない）。状態は決まり 3・4 と同じ数え方。
  方式「指差し」でも絞らない（決まり 3 のまま）。返す行に 種類=単独、候補の句 を付ける。
手で置いた値: 指示の語 DEMS、限定のラベル DET、名詞の品詞。v0.2 で 指差しの動詞 POINT、場所の助詞 PLACE、目的語の助詞 OBJ、
  形容の掛かり方 ADJ_DEP。題材の語による分岐は無い。
"""
from __future__ import annotations

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_where as W
import i49zzzzz_shiori_yesno as Y

VERSION = "栞・指示の読み出し v0.2"
DEMS = ("その", "この", "あの")
DET = ("det",)
NOUNS = ("NOUN", "PROPN")
MODES = ("絞らない", "直前", "指差し")
POINT = ("指す", "指差す", "指し示す")
PLACE = ("に", "へ")
OBJ = ("を",)
ADJ_DEP = ("acl", "amod")
FIXED, HOLD = "決定", "保留"
ALONE = False
ALONE_PRONS = ("それ", "これ", "あれ")


def _state(cand, mode):
    if not cand:
        return HOLD, None, "候補なし"
    if len(cand) == 1:
        return FIXED, cand[0], "候補が 1 つ"
    if mode == "直前":
        return FIXED, cand[-1], "最も近い候補"
    return HOLD, None, "候補が複数"


def full(table, pos):
    """表示: 掛かる形容の語と、「の」で掛かる名詞を前に付けた句。"""
    adj = [r for r in table if r["係り先の位置"] == pos and r["UPOS"] == "ADJ" and r["依存ラベル"] in ADJ_DEP]
    return "".join(r["原形"] for r in sorted(adj, key=lambda r: r["位置"])) + W.shown(table, pos)


def _near(table, pos, particles, lemmas=None):
    """pos の名詞が付く述語の行（lemmas が在ればその原形の行。pos を見ない）に、particles で付いた名詞。"""
    out = []
    for v in E.predicate_rows(table):
        if lemmas is None and not any(n["位置"] == pos for n in v["名詞"]):
            continue
        if lemmas is not None and v["原形"] not in lemmas:
            continue
        out += [dict(位置=n["位置"], 表示=full(table, n["位置"])) for n in v["名詞"]
                if n["位置"] != pos and any(p in particles for p in n["助詞"])]
    return out


def resolve(lines, parse, mode=MODES[0]):
    """lines = [{ID, 文}]（原文の順）。→ 指す側ごとの {行, 位置, 句, 候補, 状態, 指し先, 理由}。"""
    seen, out = [], []
    for ln in lines:
        table = O.word_table(parse(ln["文"]))
        by = {r["位置"]: r for r in table}
        dem = {r["係り先の位置"] for r in table if r["原形"] in DEMS and r["依存ラベル"] in DET
               and r["係り先の位置"] in by and by[r["係り先の位置"]]["UPOS"] in NOUNS}
        for r in table:
            if ALONE and r["UPOS"] == "PRON" and r["原形"] in ALONE_PRONS:
                cand = [dict(行=s["行"], 位置=s["位置"]) for s in seen]
                state, to, why = _state(cand, mode)
                out.append(dict(行=ln["ID"], 位置=r["位置"], 句=r["原形"], 候補=cand, 状態=state, 指し先=to, 理由=why,
                                引用の中か="未検証", 種類="単独", 候補の句=[s["句"] for s in seen]))
                continue
            if r["UPOS"] not in NOUNS or r["依存ラベル"] == "compound":
                continue
            me = dict(行=ln["ID"], 位置=r["位置"], 句=Y.phrase(table, r["位置"]),
                      在る所=[dict(行=ln["ID"], **x) for x in _near(table, r["位置"], PLACE)])
            if r["位置"] in dem:
                cand = [dict(行=s["行"], 位置=s["位置"]) for s in seen if s["句"] == me["句"]]
                extra = {}
                if mode == "指差し":
                    target = [dict(行=ln["ID"], **x) for x in _near(table, None, OBJ, POINT)]
                    names = {t["表示"] for t in target}
                    detail = [dict(行=s["行"], 位置=s["位置"], 在る所=s["在る所"], 一致=any(a["表示"] in names for a in s["在る所"]))
                              for s in seen if s["句"] == me["句"]]
                    extra = dict(指差しの対象=target, 候補の詳細=detail)
                    keep = [dict(行=d["行"], 位置=d["位置"]) for d in detail if d["一致"]] if target else cand
                if mode == "指差し" and target and cand:
                    if len(keep) == 1:
                        state, to, why = FIXED, keep[0], "指差しの対象に在る候補が 1 つ"
                    else:
                        state, to, why = HOLD, None, "指差しの対象に候補なし" if not keep else "候補が複数"
                elif not cand:
                    state, to, why = HOLD, None, "候補なし"
                elif len(cand) == 1:
                    state, to, why = FIXED, cand[0], "候補が 1 つ"
                elif mode == "直前":
                    state, to, why = FIXED, cand[-1], "最も近い候補"
                else:
                    state, to, why = HOLD, None, "候補が複数"
                out.append(dict(行=me["行"], 位置=me["位置"], 句=me["句"], 候補=cand, 状態=state, 指し先=to, 理由=why,
                                引用の中か="未検証", **extra))
            seen.append(me)
    return out


def run(items, parse):
    """items = [{ID, 行: [{ID, 文}]}]。"""
    return dict(版=VERSION, 件={it["ID"]: {m: resolve(it["行"], parse, m) for m in MODES} for it in items})
