"""返答が、2 組の問いのどちらに寄るかを、既存の点の差だけで見る診断（研究担当 #1508、測る側の claude、606 節、1 回）。

  python tools/kotoyui_ask_reply_lean_run.py --scenes 場面.json --out 出力.json

本体も恒久の記憶も変えない。乱数なし。答えは作らない: 判断（確定・保留）と保持はどれも「未測定」。正解の表と条件名は読まない（返答は r1〜r3 の名のまま）。
束・語・役・点の付け方は、kotoyui_ask_relation_pick_run（594 節）の物をそのまま使う。波の点は使わない。選ぶ決まり・しきい値・時の辞書は入れない。本文の行は読まず、本文側の順位も作らない。
入力 = [{"場面": 番号, "問い": [{"id": "q1"〜"q4", "q": 文}], "返答": [{"id": 名, "文": 文 か null}]}, …]。ほかの欄は読まない。
返答を解析して候補の束にし、4 つの問いへの点を出す。返答が 2 つ以上の束に分かれた時は、問いごとに点の高い束を使う（問いが複数の束に成る時と同じ決まり）。束の数と、束ごとの点も出す。
合った語は、点を取った束と、問いの束のどれかとで合った語の全部（問いが複数の束に成る時は、点より多く成る事が在る）。
差:
  前の差 = q1 への点 − q3 への点（聞き返した時の問いを残す時の手掛かり）
  後の差 = q2 への点 − q4 への点（後の言い換えだけで照合する対照）
どの問いとどの問いを比べるかは人が与える。差の向きは、対応を自力で見付けた事には成らない。
返答なし（文が null か空）は「候補なし」で、点も差も出さない（0 点とは別）。
手で置いた値: 594 節の物（述語の決まり、除く品詞、否定の語 2 つ、孫まで、点 = 一番大きい値）と、比べる問いの組 2 つ。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))

import kotoyui_ask_relation_pick_run as P  # noqa: E402

VERSION = "返答の寄りの診断 v1"
MODES = P.MODES[:2]
READ = {MODES[0]: P.flat, MODES[1]: P.roled}
DIFFS = (("前の差", "q1", "q3"), ("後の差", "q2", "q4"))
NO_CAND = "候補なし"
UNMEASURED = P.UNMEASURED


def point(q_bundles, cand, mode):
    """候補の束 1 つの点 = 問いの束のどれかとの重なりの数の、一番大きい値（594 節と同じ）。"""
    f = READ[mode]
    return max((len(f(q) & f(cand)) for q in q_bundles), default=0)


def reply(q_bundles, cands):
    """返答の束の並び → 問いごとの点・合った語・差。"""
    out = dict(候補="在る", 束の数=len(cands), 返答の束=cands, 点={}, 差={}, 使った束={}, 合った語={})
    for m in MODES:
        each = {k: [point(b, c, m) for c in cands] for k, b in q_bundles.items()}
        best = {k: max(v, default=0) for k, v in each.items()}
        used = {k: [i for i, p in enumerate(v) if p == best[k]] for k, v in each.items()}
        out["点"][m] = dict(best, 束ごと=each)
        out["差"][m] = {name: best[a] - best[b] for name, a, b in DIFFS}
        out["使った束"][m] = used
        out["合った語"][m] = {k: [P.matched(q_bundles[k], cands[i])[("平ら", "役つき")[MODES.index(m)]] for i in used[k]] for k in q_bundles}
    return out


def run(parse, scenes):
    rows, asked = [], []
    for s in scenes:
        qs = {q["id"]: P.bundles(parse(q["q"])) for q in s["問い"]}
        assert {a for d in DIFFS for a in d[1:]} <= set(qs), "q1〜q4 が揃っていない"
        asked.append(dict(場面=s["場面"], 問いの束=qs))
        for r in s["返答"]:
            got = reply(qs, P.bundles(parse(r["文"]))) if r["文"] else dict(候補=NO_CAND)
            rows.append(dict(場面=s["場面"], 返答=r["id"], 判断=UNMEASURED, 保持=UNMEASURED, **got))
    return dict(版=VERSION, 方式=list(MODES), 差=[list(d) for d in DIFFS], 問いごと=asked, 行=rows,
                数え=dict(場面の数=len(scenes), 返答の数=sum(r["候補"] != NO_CAND for r in rows), 候補なしの数=sum(r["候補"] == NO_CAND for r in rows),
                        束が分かれた返答の数=sum(r.get("束の数", 0) > 1 for r in rows), 束の無い返答の数=sum(r.get("束の数") == 0 for r in rows)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make(), json.load(open(a.scenes, encoding="utf-8")))
    res["材料の sha256"] = hashlib.sha256(open(a.scenes, "rb").read()).hexdigest()
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    o.write((json.dumps(res["数え"], ensure_ascii=False) + "\n").encode("utf-8"))
    for r in res["行"]:
        o.write((json.dumps(dict(場面=r["場面"], 返答=r["返答"], 候補=r["候補"], 束の数=r.get("束の数"), 差=r.get("差")), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
