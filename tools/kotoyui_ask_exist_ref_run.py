"""有無の問いで、保留の行の実行・否定の欄も参照する形を数える（研究担当 #1215、472 節の次の候補（3）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_ask_exist_ref_run.py --out 出力.json

材料は 467 節（U）と 471 節（V）のまま。記録の文の読みは両規則あり（469 節）、問いの読みは v0（465 節）に固定。部品は変えない。
有無の問い（U1〜U3、V1・V3・V4・V5・V7）だけを、2 つの答え方で比べる:
  現状  465 節の表からの回答（有効な行が合えば 有り、無ければ 表に無い）。
  参照  有効な行が合えば 有り（根拠はその行）。無ければ、読めた 先・日 が問いと同じ保留の行を見る（手書きの判断 4 つ）:
        (a) 実行 真・否定なし                → 有り（物の名は不明）
        (b) 否定あり・物 が空                → 無し
        (c) 否定あり・物 が在る              → 実行不明（その物を入れなかった事しか分からない）
        (d) 実行 偽・否定なし                → 実行不明（予定など）
        (a) が 1 つでも在れば (a)、次に (b)、次に (c)(d)。合う行が無ければ 不明（記録なし）。
  物「何」を全面の否定と見る判断は置かない（語ごとの救済を足さない）。「何」は物が在るとして (c) に入る。
数える物: 答えと根拠の行、正しい答えとの照らし（一致・断定しすぎ・控えめ）。正しい答えは測る側が材料と一緒に固定した物で、採点だけに使う。
  分け方: 有り・無し は断定、ほかは 不明の側。断定しすぎ = 断定したが正しい答えと違う。控えめ = 正しい答えが断定なのに 不明の側。
実際の聞き返しの文は作らない。乱数なし。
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
import i49_ledger_entry as LE  # noqa: E402
import kotoyui_ask_entry_run as E  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402
import kotoyui_ask_question_unseen_run as U  # noqa: E402
import kotoyui_ask_record_rules_run as RR  # noqa: E402
import kotoyui_ask_unseen2_run as V  # noqa: E402

VERSION = "有無の問いで保留の行を参照する v0"
# 正しい答えの分け方（採点だけ）。
TRUTH = {"U1 有無・行為は明示": "有り", "U2 有無・記録なし": "不明", "U3 有無・行わなかった": "無し",
         "V1 有無・物の名が不明で実行": "有り", "V3 有無・全面の否定": "無し", "V4 有無・予定だけ": "不明",
         "V5 有無・特定の物だけ否定": "不明", "V7 有無・記録なし": "不明"}


def build(parse, lines):
    reads = [RR.read_rec(parse(s), True, True) for s in lines]
    L, rows = E.build(reads)
    for x, r in zip(rows, reads):
        x["読み"]["否定"] = list(r.get("否定") or [])
    return L, rows


def refer(L, rows, q):
    k = q["値"]
    hit = [x for x in L.table() if x["状態"] == "有効" and x["入れ物"] == k["先"] and x["日"] == k["日"]]
    if hit:
        return dict(答え="有り", 物=[x["物"] for x in hit], 根拠=[x["ID"] for x in hit], 判断="表")
    same = [x for x in rows if x["表"]["結果"] != "記録" and x["読み"]["先"] == k["先"] and x["読み"]["日"] == k["日"]]
    if not same:
        return dict(答え="不明（記録なし）", 物=[], 根拠=[], 判断=None)
    kind = {}
    for x in same:
        r = x["読み"]
        if r["否定"]:
            kind.setdefault("c" if r["物"] not in (None, "") else "b", []).append(x)
        elif r["実行"]:
            kind.setdefault("a", []).append(x)
        else:
            kind.setdefault("d", []).append(x)
    for key, ans in (("a", "有り（物の名は不明）"), ("b", "無し"), ("c", "実行不明"), ("d", "実行不明")):
        if key in kind:
            return dict(答え=ans, 物=[x["読み"]["物"] for x in kind[key]], 根拠=["S-%d" % x["行"] for x in kind[key]], 判断=key)
    return dict(答え="不明（記録なし）", 物=[], 根拠=[], 判断=None)


def side(ans):
    a = ans if isinstance(ans, str) else ("有り" if isinstance(ans, dict) or ans else "不明")
    return "有り" if a.startswith("有り") else ("無し" if a == "無し" else "不明")


def grade(got, truth):
    g = side(got)
    if g == truth:
        return "一致"
    return "断定しすぎ" if g in ("有り", "無し") else "控えめ"


def run(parse):
    sets = dict(U=(U.LEDGER, [(n, s) for n, s, *_ in U.QUESTIONS]), V=(V.LEDGER, [(n, s) for n, s, *_ in V.QUESTIONS]))
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 材料={}, 合計={})
    tot = {a: dict(一致=0, 断定しすぎ=0, 控えめ=0) for a in ("現状", "参照")}
    for key, (lines, qs) in sets.items():
        L, rows = build(parse, lines)
        one = dict(行=rows, 問い={})
        for name, s in qs:
            if name not in TRUTH:
                continue
            qr = Q.read_q(parse(s))
            q = dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None
            if q is None or q["欄"] != "有無":
                one["問い"][name] = dict(問い=q, 正しい答え=TRUTH[name], 現状=None, 参照=None, 照らし=dict(現状="控えめ", 参照="控えめ"))
                tot["現状"]["控えめ"] += 1
                tot["参照"]["控えめ"] += 1
                continue
            now = Q.answer(L, rows, q)["表からの回答"]
            ref = refer(L, rows, q)
            g = dict(現状=grade(now, TRUTH[name]), 参照=grade(ref["答え"], TRUTH[name]))
            for a in g:
                tot[a][g[a]] += 1
            one["問い"][name] = dict(問い=q, 正しい答え=TRUTH[name], 現状=now, 参照=ref, 照らし=g)
        res["材料"][key] = one
    res["合計"] = tot
    res["手書きの判断"] = ["(a) 実行 真・否定なし → 有り（物の名は不明）", "(b) 否定あり・物 空 → 無し",
                       "(c) 否定あり・物 在る → 実行不明", "(d) 実行 偽・否定なし → 実行不明", "順: a, b, c/d"]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / %s / 出力 sha256 %s\n" % (VERSION, Q.VERSION, LE.VERSION,
                                               hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for key, v in res["材料"].items():
        for name, y in v["問い"].items():
            w(dict(材料=key, 問い=name, **{k: y[k] for k in ("正しい答え", "現状", "参照", "照らし")}))
    w(dict(合計=res["合計"]))


if __name__ == "__main__":
    main()
