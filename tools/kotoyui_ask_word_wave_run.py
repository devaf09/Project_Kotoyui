"""入力の単位（文字の二つ組・内容語）と演算（直接の近さ・波の近さ）を分けて並べる（研究担当 #1262、測る側の claude、1 回）。

  python tools/kotoyui_ask_word_wave_run.py --out 出力.json

問い 2 つと返事 8 つは 498 節のまま（tools/kotoyui_ask_word_input_run の Q・REPLIES・PAIRS）。話者の記号は付けない。
単位: 二つ組 = 文の文字 2 つ組の並び（重なりも落とさない。text_key と同じ）。内容語 = 解析の口の見出し語のうち、
  state_text の CONTENT の品詞の物の並び（重なりも落とさない）。
演算: 直接 = i49zzzk_text_scene.cos（数えどうし）。波 = 項目ごとに i49zzzs_bind_state.gram_wave(項目, 1024) を作り、
  i49zzzzz_p0b34.memory で足して位相だけにした物どうしを i49zzzzz_reread_context.near で比べる。
  項目が 0 個の時は text_key と同じく全部 1 の波にする。次元・符号化・近さは既存のまま。足すのは繋ぎだけ。
作りの確かめ: 二つ組の波が text_key(文) と同じか（要素の差の一番大きい値と、近さの差の一番大きい値）。
選ぶ規則・閾値・表の更新は無し。返す物: 候補ごとの近さ、差（缶引く籠）、項目の数、対で差の向きが逆か。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49zzzk_text_scene as K  # noqa: E402
import i49zzzp_state_text as ST  # noqa: E402
import i49zzzs_bind_state as SB  # noqa: E402
import i49zzzzz_p0b34 as P34  # noqa: E402
import i49zzzzz_reread_context as RC  # noqa: E402
import kotoyui_ask_word_input_run as W  # noqa: E402

VERSION = "入力の単位と演算の切り分け v0"
Q, REPLIES, PAIRS = W.Q, W.REPLIES, W.PAIRS
UNITS = ("二つ組", "内容語")
OPS = ("直接", "波")
DIMS = RC.DIMS


def items(unit, text, toks):
    if unit == UNITS[0]:
        t = "".join(text.split())
        return [t[i:i + 2] for i in range(len(t) - 1)]
    return [l for l, u in toks if u in ST.CONTENT]


def wave_of(xs):
    if not xs:
        return np.ones(DIMS, dtype=np.complex64)
    return P34.memory([SB.gram_wave(x, DIMS) for x in xs])


def near(op, a, b, wa, wb):
    if op == OPS[0]:
        return K.cos(Counter(a), Counter(b))
    return RC.near(wa, wb)


def run(parse):
    texts = list(Q.values()) + [v[0] for v in REPLIES.values()]
    toks = {t: W.words(parse, t) for t in texts}
    it = {t: {u: items(u, t, toks[t]) for u in UNITS} for t in texts}
    wv = {t: {u: wave_of(it[t][u]) for u in UNITS} for t in texts}
    chk_el = max(float(np.max(np.abs(wv[t][UNITS[0]] - SB.text_key(t, DIMS)))) for t in texts)
    chk_near = max(abs(RC.near(wv[q][UNITS[0]], wv[t][UNITS[0]]) - RC.near(SB.text_key(q, DIMS), SB.text_key(t, DIMS)))
                   for q in Q.values() for t in texts)
    res = dict(版=VERSION, 次元=DIMS, 単位=list(UNITS), 演算=list(OPS),
               作りの確かめ=dict(要素の差の一番大きい値=round(chk_el, 9), 近さの差の一番大きい値=round(chk_near, 9)),
               問いの項目の数={k: {u: len(it[q][u]) for u in UNITS} for k, q in Q.items()}, 例={}, 対={})
    for rname, (reply, right) in REPLIES.items():
        per = {}
        for u in UNITS:
            for op in OPS:
                nr = {k: round(near(op, it[Q[k]][u], it[reply][u], wv[Q[k]][u], wv[reply][u]), 6) for k in Q}
                per["%s・%s" % (u, op)] = dict(近さ=nr, 差_缶引く籠=round(nr["缶"] - nr["籠"], 6))
        res["例"][rname] = dict(返事=reply, 名指し=right, 項目の数={u: len(it[reply][u]) for u in UNITS}, 組=per)
    for pname, (a, b) in PAIRS.items():
        res["対"][pname] = {}
        for key in res["例"][a]["組"]:
            da, db = res["例"][a]["組"][key]["差_缶引く籠"], res["例"][b]["組"][key]["差_缶引く籠"]
            res["対"][pname][key] = dict(差=[da, db], 向きが逆=(da > 0 > db), 両方同じ=(da == db))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as P
    res = run(P.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    w(dict(作りの確かめ=res["作りの確かめ"], 問いの項目の数=res["問いの項目の数"]))
    for rname, v in res["例"].items():
        w(dict(返事=rname, 項目の数=v["項目の数"], **{k: y["近さ"] | dict(差=y["差_缶引く籠"]) for k, y in v["組"].items()}))
    w(dict(対=res["対"]))


if __name__ == "__main__":
    main()
