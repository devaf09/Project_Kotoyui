"""試験環境「栞」の中だけの参考条件: 役割の対応の数を保存し、未使用の文へ読み出す（掲示板 #465〜#467）。栞・役割の数 v0.1。

これは栞の中の参考条件で、ことゆいの本体の恒久記憶にも、回答の機能にもつながない。
学び（数え上げ）: 「同じ出来事」と試験側が印を付けた文の対ごとに、両方の文の語の表（観測器 v0.2 の word_table）を取る。
  同じ原形の名詞を重ね、(前の文での 係り先の原形, 依存ラベル, 付いた助詞) → (後の文での 同じ 3 つ) の数を足す。
  名前と位置は重ねる時にだけ使い、数える鍵には入れない。解析の結果は直さない（係り先が述語でなくても、その値のまま数える）。
保存: 数をそのまま JSON に書く。別のプロセスで読み直し、同じ対から数え直した数と一致するかを確かめられる。
読み出し: 試験側が対象の役割（例: (V2, nsubj, が)）を明示して渡す。未使用の文の各名詞について、
  その名詞の (係り先の原形, 依存ラベル, 助詞) → 対象の役割 の数（支持数）を全部返す。0 も同点もそのまま記録する。
  名前の一覧や答えは渡さない。一人を選ぶ事はしない（人物回答・「誰」を解いた・汎化した、とは数えない）。
乱数なし。
"""
from __future__ import annotations

import hashlib
import json

import i49zzzzz_shiori_observe as O

VERSION = "栞・役割の数 v0.1"
NOUNS = ("NOUN", "PROPN")


def noun_keys(table):
    """語の表 → [(位置, 原形, (係り先の原形, 依存ラベル, 助詞))]（名詞だけ、位置の順）。"""
    return [(r["位置"], r["原形"], (r["係り先の原形"], r["依存ラベル"], "".join(r["付いた助詞"]))) for r in table if r["UPOS"] in NOUNS]


def new_state():
    return dict(版=VERSION, 経験の対=0, 対応={})


def _k(a, b):
    return json.dumps([list(a), list(b)], ensure_ascii=False)


def learn(state, pairs, parse):
    """pairs = [dict(ID, 前, 後)]（同じ出来事の印は試験側が付けた物）。→ 対ごとの記録 [dict(ID, 重なった名詞の数, 前の名詞, 後の名詞)]。state を書き換える。"""
    rows = []
    for p in pairs:
        a = {n: k for _, n, k in noun_keys(O.word_table(parse(p["前"])))}
        b = {n: k for _, n, k in noun_keys(O.word_table(parse(p["後"])))}
        shared = sorted(set(a) & set(b))
        for n in shared:
            key = _k(a[n], b[n])
            state["対応"][key] = state["対応"].get(key, 0) + 1
        state["経験の対"] += 1
        rows.append(dict(ID=p["ID"], 重なった名詞の数=len(shared), 前の名詞=len(a), 後の名詞=len(b)))
    return rows


def fingerprint(state):
    return hashlib.sha256(json.dumps(state, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def dump(state):
    return json.dumps(dict(state, 指紋=fingerprint(state)), ensure_ascii=False, sort_keys=True, indent=1)


def load(text):
    d = json.loads(text)
    fp = d.pop("指紋")
    assert d.get("版") == VERSION, f"版が違う: {d.get('版')}"
    assert fingerprint(d) == fp, "保存した数の指紋が合わない"
    return d


def support(state, key, target):
    """名詞の鍵 key → 対象の役割 target の数。"""
    return state["対応"].get(_k(key, target), 0)


def read(state, sentence, target, parse):
    """未使用の文の各名詞について、対象の役割への支持数を全部返す。→ dict(名詞=[dict(位置, 原形, 鍵, 支持数)], 最大の支持数, 最大の名詞の数)。"""
    target = tuple(target)
    rows = [dict(位置=i, 原形=n, 鍵=list(k), 支持数=support(state, k, target)) for i, n, k in noun_keys(O.word_table(parse(sentence)))]
    top = max((r["支持数"] for r in rows), default=0)
    return dict(名詞=rows, 最大の支持数=top, 最大の名詞の数=sum(r["支持数"] == top for r in rows), 選択="しない")
