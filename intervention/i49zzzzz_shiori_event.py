"""栞・述語の読み出し v0.1（掲示板 #500、観察だけ）。

語の表（観測器 v0.2）から、動詞ごとに、実際につながった語を原文の位置と一緒に並べる:
  名詞の子（位置・原形・依存ラベル・助詞）、助動詞の子（aux・cop の位置と原形）、その他の子（advmod など）、動詞自身の係り先（位置・原形・ラベル）。
役割の支持（仮配線 v0.1 の ask）は別欄に置く。判定はしない（否定語の一覧・予定語の一覧・閾値・選択の規則は持たない）。
解析結果・人が読んだ答え・現行機構が自力で出せた答え、を混ぜないため、人が読んだ答えは入力に入れない。
"""
from __future__ import annotations

import i49zzzzz_shiori_observe as O
import i49zzzzz_shiori_roles as R

VERSION = "栞・述語の読み出し v0.1"
NOUNS = ("NOUN", "PROPN", "PRON")


def predicate_rows(table):
    """語の表 → 動詞ごとの行。"""
    out = []
    for v in table:
        if v["UPOS"] != "VERB":
            continue
        kids = [r for r in table if r["係り先の位置"] == v["位置"] and r["位置"] != v["位置"]]
        out.append(dict(
            位置=v["位置"], 原形=v["原形"],
            係り先=dict(位置=v["係り先の位置"], 原形=v["係り先の原形"], ラベル=v["依存ラベル"]),
            名詞=[dict(位置=r["位置"], 原形=r["原形"], ラベル=r["依存ラベル"], 助詞=r["付いた助詞"]) for r in kids if r["UPOS"] in NOUNS],
            助動詞=[dict(位置=r["位置"], 原形=r["原形"], ラベル=r["依存ラベル"]) for r in kids if r["依存ラベル"] in ("aux", "cop")],
            その他=[dict(位置=r["位置"], 原形=r["原形"], UPOS=r["UPOS"], ラベル=r["依存ラベル"]) for r in kids
                   if r["UPOS"] not in NOUNS and r["依存ラベル"] not in ("aux", "cop", "punct", "case")]))
    return out


def read_item(item, question, state, parse):
    """item = {ID, 文}。→ 述語の行（本文）、問いの述語の行、役割の支持（別欄）。"""
    table = O.word_table(parse(item["文"]))
    qtable = O.word_table(parse(question))
    ask = R.ask(state, question, [dict(ID=item["ID"], 文=item["文"])], parse) if state is not None else None
    return dict(ID=item["ID"], 文=item["文"], 述語=predicate_rows(table), 問い=question, 問いの述語=predicate_rows(qtable),
                役割の支持=ask, 判定="しない")
