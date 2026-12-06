"""試験環境「栞」の観測器 v0.1（掲示板 #459）: 問いと出典つきの文だけを既存の解析に通し、取り出せる物を並べる。

これは観測器で、人物を選ばない（選択は「未接続」）。三例専用の助詞の分岐や新しい選択器は足さない。
入力は {ID, 問い, 文=[{出典ID, 本文}]} だけ（候補の一覧・正解名・札は入れない。入っていたら止まる）。
使う既存の物:
  語の並び = 解析器（GiNZA、`tools/i49zzzzz_shiori_run.py` の make_parse と同じ形）の (番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)。
  物・動作・組 = `i49zzzzz_demo_log.keys`（組は (名詞, 述語) で、掛かり方を持たない）。
  名詞の間の道 = `i49zzzzz_demo_log.dep_path`（掛かり方の名前と向きの並び）。
  問いとの近さ = 問いの波（`near(wave)`）と文字の二つ組の数（`grams`）。
  名詞に付く語 = 語の並びの中で、その名詞に「case」で掛かる語の表の形（解析器の出力をそのまま読むだけ）。
出力は機械が出した物だけ。研究者の解釈と人物選択の欄は別に置き、ここでは埋めない。
乱数なし。
"""
from __future__ import annotations

import i49zzzzz_demo_log as D
import i49zzzzz_reread_context as C

VERSION = "栞・観測器 v0.2"
# v0.2（#461）: 既存の出力と並べて「新しく保存した情報」= 語の表（全語の位置・原形・係り先の位置と原形・依存ラベル・付いた助詞）を足した。
#   語の表は検索・採点・選択に使わない。既存の鍵から漏れた語も行から落とさない。
ALLOWED = {"ID", "問い", "文"}
SENT = {"出典ID", "本文"}


def check(item):
    extra = set(item) - ALLOWED
    assert not extra, f"入力に許していない欄が有る: {sorted(extra)}"
    for s in item["文"]:
        assert set(s) == SENT, f"文の欄が違う: {sorted(s)}"


def _case(toks):
    """名詞ごとに、case で掛かる語の表の形（解析器の出力をそのまま）。→ {名詞の番号: [表の形]}。"""
    out = {}
    for t in toks:
        if t[4].lower() == "case":
            out.setdefault(t[3], []).append(t[5])
    return out


def word_table(toks):
    """新しく保存した情報（記録だけ）: 全語について 位置・原形・係り先の位置と原形・依存ラベル・付いた助詞（case で掛かる語の表の形）。"""
    by = {t[0]: t for t in toks}
    case = _case(toks)
    return [dict(位置=t[0], 原形=t[1], UPOS=t[2], 係り先の位置=t[3], 係り先の原形=by[t[3]][1] if t[3] in by and t[3] != t[0] else None,
                 依存ラベル=t[4], 付いた助詞=case.get(t[0], [])) for t in toks]


def read_one(toks):
    """1 文の語の並びから、既存の取り出し（既存の出力）と、語の表（新しく保存した情報）を分けて並べる。"""
    by = {t[0]: t for t in toks}
    k = D.keys(toks)
    case = _case(toks)
    nouns = [t for t in toks if t[2] in D.NOUNS]
    preds = [t for t in toks if t[2] in D.PRED]
    paths = {}
    for i, a in enumerate(nouns):
        for b in nouns[i + 1:]:
            if a[1] != b[1]:
                paths[f"{a[1]}→{b[1]}"] = D.dep_path(toks, {a[1]}, {b[1]})
    return dict(
        語の並び=[dict(番号=t[0], 見出し語=t[1], UPOS=t[2], 掛かる先=t[3], 掛かり方=t[4], 表の形=t[5]) for t in toks],
        既存の出力=dict(物=sorted(k["物"]), 動作=sorted(k["動作"]), 組=sorted("＋".join(x) for x in k["組"]), 名詞の間の道=paths),
        新しく保存した情報=dict(語の表=word_table(toks)),
        名詞=[dict(見出し語=t[1], 掛かり方=t[4], 掛かる先=by[t[3]][1] if t[3] in by else None, 付く語=case.get(t[0], [])) for t in nouns],
        述語=[dict(見出し語=t[1], 掛かり方=t[4]) for t in preds])


def observe(item, parse):
    """→ dict(版, ID, 問い=read_one, 文=[dict(出典ID, 近さ, 取り出し)], 人物選択=未接続, 研究者の解釈=空)。"""
    check(item)
    q = item["問い"]
    qw, qg = C.wave(q), C.grams(q)
    rows = []
    for s in item["文"]:
        rows.append(dict(出典ID=s["出典ID"], 近さ=dict(問いの波=round(C.near(qw, C.wave(s["本文"])), 4), 文字の二つ組=len(C.grams(s["本文"]) & qg)),
                         取り出し=read_one(parse(s["本文"]))))
    return dict(版=VERSION, ID=item["ID"], 問い=read_one(parse(q)), 文=rows, 人物選択=dict(状態="未接続"), 研究者の解釈=None)
