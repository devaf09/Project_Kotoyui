"""文字の二つ組と語の単位で、返事と二つの問いに何が共通するかを並べる（研究担当 #1259、測る側の claude、1 回）。

  python tools/kotoyui_ask_word_input_run.py --out 出力.json

使う既存の部品: 語の見方は i49zzzp_state_text（96〜97 節）の VIEWS と CONTENT、近さは i49zzzk_text_scene.cos、
  文字の二つ組は i49zzzk_text_scene.grams（state_text の「文字 2 つ組」と同じ）。
  state_text の入力は conllu なので、解析の口（kotoyui_parser.make、中身 GiNZA）の出力から（見出し語, UPOS）の数えを作る所だけ足す。
  記号（PUNCT・SYM）は read_conllu と同じく除く。
選ぶ規則・閾値・表の更新は無し。guess_near の「同点は先の行」も使わない。近さと差を並べるだけ。
問いは 497 節と同じ 2 つ（違いは 1 字）。返事は 497 節の 5 つに 3 つを足した 8 つ（先に固定）。
行の形（「私「…」」）は付けない。文だけを比べる（497 節は行全体の二つ組だったので、二つ組の数は 497 節と並べない）。
返す物: 見方ごと・候補ごとの共通の項目・候補だけに共通の項目・近さ、二候補の近さの差、
  対（缶版と籠版）で差の向きが逆になるか、問いの順を逆にして変わるか（作りの確かめ: 近さは問いごとに別々なので変わらない見込み）、
  返事の見出し語の並び（名が語として入るかを見る為）。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49zzzk_text_scene as K  # noqa: E402
import i49zzzp_state_text as ST  # noqa: E402

VERSION = "語単位の入力の並べ v0"
Q = {"缶": "13日に缶に入れた物は何ですか？", "籠": "13日に籠に入れた物は何ですか？"}
ORDERS = {"缶・籠": ["缶", "籠"], "籠・缶": ["籠", "缶"]}
REPLIES = {"缶の方は": ("缶の方はボタンだよ", "缶"), "籠の方は": ("籠の方はボタンだよ", "籠"),
           "缶に入れたのは": ("缶に入れたのはボタンだよ", "缶"), "籠に入れたのは": ("籠に入れたのはボタンだよ", "籠"),
           "手掛かりなし": ("ボタンだよ", None),
           "入れたのは": ("入れたのはボタンだよ", None),
           "缶に入れたのは知らない": ("缶に入れたのは知らない", "缶"), "籠に入れたのは知らない": ("籠に入れたのは知らない", "籠")}
PAIRS = {"の方は": ("缶の方は", "籠の方は"), "に入れたのは": ("缶に入れたのは", "籠に入れたのは"),
         "知らない": ("缶に入れたのは知らない", "籠に入れたのは知らない")}
SKIP = ("PUNCT", "SYM")


def words(parse, text):
    """解析の口の出力 → [(見出し語, UPOS)]（記号は除く）。"""
    return [(t[1], t[2]) for t in parse(text) if t[2] not in SKIP]


def counts(name, toks, text):
    if name == ST.VIEWS[0]:
        return K.grams(text)
    keep = {ST.VIEWS[1]: lambda u: True, ST.VIEWS[2]: lambda u: u not in ST.CONTENT,
            ST.VIEWS[3]: lambda u: u in ST.CONTENT}[name]
    return Counter(l for l, u in toks if keep(u))


def one(order, reply, cnt):
    r = cnt[reply]
    out = {}
    for name in ST.VIEWS:
        shared = {k: sorted(set(cnt[Q[k]][name]) & set(r[name])) for k in order}
        a, b = order
        only = {a: sorted(set(shared[a]) - set(shared[b])), b: sorted(set(shared[b]) - set(shared[a]))}
        near = {k: round(K.cos(cnt[Q[k]][name], r[name]), 6) for k in order}
        out[name] = dict(共通=shared, 候補だけ=only, 近さ=near, 差_缶引く籠=round(near["缶"] - near["籠"], 6))
    return out


def run(parse):
    texts = list(Q.values()) + [v[0] for v in REPLIES.values()]
    toks = {t: words(parse, t) for t in texts}
    cnt = {t: {n: counts(n, toks[t], t) for n in ST.VIEWS} for t in texts}
    res = dict(版=VERSION, 見方=list(ST.VIEWS), 内容語の品詞=list(ST.CONTENT), 問い=Q,
               問いの語={k: toks[q] for k, q in Q.items()}, 例={}, 対={}, 順への依存={})
    for rname, (reply, right) in REPLIES.items():
        res["例"][rname] = dict(返事=reply, 名指し=right, 返事の語=toks[reply],
                               順={o: one(ks, reply, cnt) for o, ks in ORDERS.items()})
    for pname, (a, b) in PAIRS.items():
        res["対"][pname] = {}
        for n in ST.VIEWS:
            da, db = (res["例"][x]["順"]["缶・籠"][n]["差_缶引く籠"] for x in (a, b))
            res["対"][pname][n] = dict(差=[da, db], 向きが逆=(da > 0 > db), 両方同じ=(da == db))
    for rname, v in res["例"].items():
        x, y = v["順"]["缶・籠"], v["順"]["籠・缶"]
        res["順への依存"][rname] = any(x[n]["近さ"] != y[n]["近さ"] for n in ST.VIEWS)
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
    w(dict(問いの語=res["問いの語"]))
    for rname, v in res["例"].items():
        w(dict(返事=rname, 語=v["返事の語"]))
        for n, y in v["順"]["缶・籠"].items():
            w(dict(返事=rname, 見方=n, **y))
    w(dict(対=res["対"]))
    w(dict(順への依存=res["順への依存"]))


if __name__ == "__main__":
    main()
