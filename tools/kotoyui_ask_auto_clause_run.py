"""手の区切りと、既存の係り受けの部品による自動のまとまりを比べる（研究担当 #1272、測る側の claude、1 回）。

  python tools/kotoyui_ask_auto_clause_run.py --out 出力.json

使う既存の部品（新しい規則は無し）:
  i49zzzz_target_verb: is_head（頭は VERB・ADJ だけ）、clause_head（掛かる先を辿って最初の頭）、
    extract(語, 対象)（対象の述語と言い方）、segment(語, 対象)（読点・句点で切った区間のうち対象を含む物）。
  i49_ledger_entry.read（v0.2、主な述語に直接付く否定だけ）。
対象の文字列（缶・籠）は手渡し（extract と segment がそう求める）。名の正解（どちらが品名か）は渡さない。
材料（先に固定、12 文）: 503 節の 4 文、その読点を除いた 4 文、
  「缶は知っているけど籠は知らない」と左右の逆（研究担当の対照）、「缶は知らないけど籠は知っている」と左右の逆（前半が否定）。
手の区切り（手置き、12 個）: 文字の位置で 2 つに分ける（HAND_CUT）。語は始まりの文字の位置で前か後に入る。
文は 1 回だけ解析に掛ける。返す物: 語の並び（見出し語・品詞・掛かる先・掛かり方・表の形）、
  内容語ごとの自動の頭、頭ごとのまとまり、両方の名が同じまとまりに入るか（混入）、
  対象ごとに: extract の述語と言い方・否定（言い方に ぬ・ない が在るか）、segment の区間、手の節の内容語と否定、
  自動と手で、対象と同じまとまりの内容語が一致するか。read の主な述語と否定。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49zzzp_state_text as ST  # noqa: E402
import i49zzzz_target_verb as TV  # noqa: E402

VERSION = "手の区切りと自動のまとまり v0"
NAMES = ("缶", "籠")
TEXTS = {
    "②缶": "缶はボタンで、籠は知らない", "②籠": "籠はボタンで、缶は知らない",
    "③缶": "籠は知らないけど、缶はボタンだよ", "③籠": "缶は知らないけど、籠はボタンだよ",
    "②缶・読点なし": "缶はボタンで籠は知らない", "②籠・読点なし": "籠はボタンで缶は知らない",
    "③缶・読点なし": "籠は知らないけど缶はボタンだよ", "③籠・読点なし": "缶は知らないけど籠はボタンだよ",
    "後半否定・缶": "缶は知っているけど籠は知らない", "後半否定・籠": "籠は知っているけど缶は知らない",
    "前半否定・缶": "缶は知らないけど籠は知っている", "前半否定・籠": "籠は知らないけど缶は知っている",
}
# 手の区切り: 後の節が始まる文字の位置（読点は前の節の終わりに入り、記号として除かれる）。
HAND_CUT = {
    "②缶": 7, "②籠": 7, "③缶": 9, "③籠": 9,
    "②缶・読点なし": 6, "②籠・読点なし": 6, "③缶・読点なし": 8, "③籠・読点なし": 8,
    "後半否定・缶": 9, "後半否定・籠": 9, "前半否定・缶": 8, "前半否定・籠": 8,
}
SKIP = ("PUNCT", "SYM")


def starts(toks):
    out, k = {}, 0
    for t in toks:
        out[t[0]] = k
        k += len(t[5])
    return out


def is_content(t):
    return t[2] in ST.CONTENT and t[2] not in SKIP


def neg_of(ts):
    return [t[1] for t in ts if t[1] in LE.NEG]


def run(parse):
    res = dict(版=VERSION, 名=list(NAMES), 手の区切り=HAND_CUT, 例={}, 混入の数=0)
    for name, text in TEXTS.items():
        toks = [tuple(t) for t in parse(text)]
        st = starts(toks)
        cut = HAND_CUT[name]
        heads = {t[0]: TV.clause_head(toks, t) for t in toks if is_content(t)}
        groups = {}
        for t in toks:
            if t[0] in heads:
                h = heads[t[0]]
                groups.setdefault("%s@%d" % (h[5], h[0]) if h else "頭なし", []).append(t[1])
        mixed = [g for g, ls in groups.items() if g != "頭なし" and all(n in ls for n in NAMES)]
        hand = {"前": [t for t in toks if st[t[0]] < cut], "後": [t for t in toks if st[t[0]] >= cut]}
        per = {}
        for n in NAMES:
            tt = TV.target_tokens(toks, n)
            ex = TV.extract(toks, n)
            seg = TV.segment(toks, n)
            side = None
            if tt:
                side = "前" if st[tt[0][0]] < cut else "後"
            h = heads.get(tt[0][0]) if tt else None
            auto_set = sorted(groups.get("%s@%d" % (h[5], h[0]) if h else "頭なし", [])) if tt else []
            hand_set = sorted(t[1] for t in hand[side] if is_content(t)) if side else []
            per[n] = dict(自動の頭=(h[5] if h else None), 自動のまとまり=auto_set, 手の節=side, 手の節の内容語=hand_set,
                          自動と手が一致=(auto_set == hand_set and h is not None),
                          extract=dict(述語=ex["述語"], 言い方=[t[5] for t in ex["言い方"]], 否定=neg_of(ex["言い方"]),
                                       節の順=ex["節の順"]),
                          segment=[t[5] for t in seg], 手の節の否定=neg_of(hand[side]) if side else [])
        led = LE.read(toks)
        res["例"][name] = dict(文=text, 語=[list(t) for t in toks], まとまり=groups, 混入=mixed, 対象=per,
                              read=dict(主な述語=led["主な述語"], 否定=led["否定"]))
        res["混入の数"] += bool(mixed)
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
    for name, v in res["例"].items():
        w(dict(例=name, 語=[(t[1], t[2], t[3], t[4]) for t in v["語"]]))
        w(dict(例=name, まとまり=v["まとまり"], 混入=v["混入"], read=v["read"]))
        for n, y in v["対象"].items():
            w(dict(例=name, 対象=n, **y))
    w(dict(混入の数=res["混入の数"]))


if __name__ == "__main__":
    main()
