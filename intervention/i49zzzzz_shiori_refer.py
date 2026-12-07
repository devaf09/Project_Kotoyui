"""栞・指示の読み出し v0.1（掲示板 #601・#603、小さな読み出し）。

指示の語（DEMS）が付いた名詞が、先に出たどの言及を指すかを、原文の位置で返す。
決まり（測る前に固定）:
  1. 指示の語が限定（DET）で付いた名詞を「指す側」とする。
  2. 候補 = 指す側より前（前の行、または同じ行の前の位置）に出た、同じ句（複合を前に付けた原形）の名詞の言及すべて。
  3. 候補が 1 つなら 決定（理由: 候補が 1 つ）。0 なら 保留（候補なし）。2 つ以上なら 保留（候補が複数）で、候補を全部返す。
     絞り込みはしない（指差し・色・容器・発話の向きなどは読まない）。
  4. 対照「直前」: 候補が 1 つ以上なら、いつも原文で最も近い候補を選ぶ。保留は候補なしの時だけ。
  5. 指す側が引用の中かどうかは調べない（未検証と記す）。
知っている弱点（直していない）: 言及の数を個体の数の代わりに使っている。1 つの言及が 2 つ以上の個体を指す文では、決定と誤る。
手で置いた値: 指示の語 DEMS、限定のラベル DET、名詞の品詞。題材の語による分岐は無い。
"""
from __future__ import annotations

import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_yesno as Y

VERSION = "栞・指示の読み出し v0.1"
DEMS = ("その", "この", "あの")
DET = ("det",)
NOUNS = ("NOUN", "PROPN")
MODES = ("絞らない", "直前")
FIXED, HOLD = "決定", "保留"


def resolve(lines, parse, mode=MODES[0]):
    """lines = [{ID, 文}]（原文の順）。→ 指す側ごとの {行, 位置, 句, 候補, 状態, 指し先, 理由}。"""
    seen, out = [], []
    for ln in lines:
        table = O.word_table(parse(ln["文"]))
        by = {r["位置"]: r for r in table}
        dem = {r["係り先の位置"] for r in table if r["原形"] in DEMS and r["依存ラベル"] in DET
               and r["係り先の位置"] in by and by[r["係り先の位置"]]["UPOS"] in NOUNS}
        for r in table:
            if r["UPOS"] not in NOUNS or r["依存ラベル"] == "compound":
                continue
            me = dict(行=ln["ID"], 位置=r["位置"], 句=Y.phrase(table, r["位置"]))
            if r["位置"] in dem:
                cand = [dict(行=s["行"], 位置=s["位置"]) for s in seen if s["句"] == me["句"]]
                if not cand:
                    state, to, why = HOLD, None, "候補なし"
                elif len(cand) == 1:
                    state, to, why = FIXED, cand[0], "候補が 1 つ"
                elif mode == "直前":
                    state, to, why = FIXED, cand[-1], "最も近い候補"
                else:
                    state, to, why = HOLD, None, "候補が複数"
                out.append(dict(me, 候補=cand, 状態=state, 指し先=to, 理由=why, 引用の中か="未検証"))
            seen.append(me)
    return out


def run(items, parse):
    """items = [{ID, 行: [{ID, 文}]}]。"""
    return dict(版=VERSION, 件={it["ID"]: {m: resolve(it["行"], parse, m) for m in MODES} for it in items})
