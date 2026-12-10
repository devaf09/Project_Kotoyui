"""出来事の控え v0.1（掲示板 #738、開発用の切り替え。記録だけ。回答・票・経験は変えない）。

ねらい: 受けた時に既に読めている「何を・どうした」（述語と、付いた名詞）を、場所の無い行でも、質問の前に、言及ごとに控える。
  後の行の「（動詞）した 物」という言及から、前の行の「物 を（同じ動詞）した」出来事へ、さらに指示の語で前の言及へ、本文に基づく対応を辿れるかを見る。
決まり（測る前に固定）:
  控え: 行ごとに、述語（動詞）の行 = 位置・原形・付いた名詞（位置・句・係り方・助詞）。名詞ごとの修飾 = 連体で掛かる動詞（位置・原形）。主体が書かれていなければ補わない。
  経路: 修飾の動詞を持つ言及 M（行 L）について、
    段 1（された事）: L より前の行の述語の行のうち、原形が M の修飾の動詞と同じで、M と同じ句の名詞が付いた行を集める（連体で掛かる先は「付いた名詞」に入らない）。
       ちょうど 1 つなら 決定。0 なら 不明（出来事の控えなし）。2 つ以上なら 不明（候補が複数）で、全部を並べる。
    段 2（指示の語）: 段 1 で決まった言及について、既存の指示の読み出し v0.2（指差し）がその言及を指す側として 決定 していれば、指し先の言及へ進む。
       検出なし・保留なら 不明（指示の根拠なし）。「別の物と識別した」という状態は無い。
    終わりの言及の、行・位置・修飾の動詞を記す。段 2 は 1 回だけ（指し先からさらに辿らない）。
  経路が出来ても、所在を正しく答えた事には数えない。票の取り下げ・経験の更新はしない。
手で置いた値: 修飾の係り方（物の場所の読み出しの ACL）、段 2 は 1 回だけ。新しい語の表・波・しきい値は無い。
"""
from __future__ import annotations

import i49zzzzz_shiori_event as E
import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_refer as RF
import i49zzzzz_shiori_where as W
import i49zzzzz_shiori_yesno as Y

VERSION = "出来事の控え v0.1"
FIXED, UNKNOWN = "決定", "不明"
NO_EVENT, MANY, NO_REFER = "出来事の控えなし", "候補が複数", "指示の根拠なし"


def note(line_id, text, parse):
    """1 行 → 控え（述語の行と、名詞ごとの修飾）。"""
    table = O.word_table(parse(text))
    preds = [dict(位置=v["位置"], 原形=v["原形"],
                  名詞=[dict(位置=n["位置"], 句=Y.phrase(table, n["位置"]), 係り方=n["ラベル"], 助詞=n["助詞"]) for n in v["名詞"]])
             for v in E.predicate_rows(table)]
    mods = [dict(位置=r["位置"], 句=Y.phrase(table, r["位置"]),
                 修飾=[dict(位置=v["位置"], 原形=v["原形"]) for v in table
                     if v["UPOS"] == "VERB" and v["係り先の位置"] == r["位置"] and v["依存ラベル"] in W.ACL and v["位置"] != r["位置"]])
            for r in table if r["UPOS"] in W.NOUNS]
    return dict(行=int(line_id), 述語=preds, 言及=[m for m in mods if m["修飾"]])


def paths(notes, lines, parse):
    """控えと受けた行 → 修飾つきの言及ごとの経路。lines = 受けた文の並び（指示の読み出しに渡す）。"""
    refs = {(int(r["行"]), r["位置"]): r for r in RF.resolve([dict(ID=str(i + 1), 文=s) for i, s in enumerate(lines)], parse, RF.MODES[2])}
    mod_of = {(n["行"], m["位置"]): m["修飾"] for n in notes for m in n["言及"]}
    out = []
    for n in notes:
        for m in n["言及"]:
            for verb in m["修飾"]:
                hits = [dict(行=p["行"], 述語の位置=v["位置"], 言及の位置=x["位置"], 係り方=x["係り方"])
                        for p in notes if p["行"] < n["行"] for v in p["述語"] if v["原形"] == verb["原形"]
                        for x in v["名詞"] if x["句"] == m["句"]]
                rec = dict(言及=dict(行=n["行"], 位置=m["位置"]), 修飾の動詞の位置=verb["位置"], 段1の候補=hits)
                if len(hits) != 1:
                    out.append(dict(rec, 段1=UNKNOWN, 段1の理由=NO_EVENT if not hits else MANY, 段2=None, 終わり=None))
                    continue
                at = (hits[0]["行"], hits[0]["言及の位置"])
                ref = refs.get(at)
                if ref is None or ref["状態"] != RF.FIXED:
                    why = NO_REFER + ("（検出なし）" if ref is None else "（保留: " + str(ref["理由"]) + "）")
                    out.append(dict(rec, 段1=FIXED, 段1の理由=None, 段2=UNKNOWN, 段2の理由=why, 終わり=None))
                    continue
                end = (int(ref["指し先"]["行"]), ref["指し先"]["位置"])
                out.append(dict(rec, 段1=FIXED, 段1の理由=None, 段2=FIXED, 段2の理由=ref["理由"],
                                終わり=dict(行=end[0], 位置=end[1], 修飾の動詞の位置=[v["位置"] for v in mod_of.get(end, [])])))
    return out
