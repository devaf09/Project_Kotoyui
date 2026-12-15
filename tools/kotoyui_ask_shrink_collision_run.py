"""先の縮みの衝突を確かめる（研究担当 #1220、474 節の次の候補（1）、測る側の claude、1 回）。

  python tools/kotoyui_ask_shrink_collision_run.py --out 出力.json

材料（例ごとの表の文・問い・正しい答え・開くべき行）は、測る側が解析器に通す前にここへ書いて固定した。規則の追加なし。
記録の文の読みは両規則あり（469 節）、問いの読みは v0（465 節）。物の問いは 465 節の表からの回答と入口、有無の問いは 473 節の参照の答え方。
例: 「中」の対、「中」を除いた対、報告の順を逆にした「中」の対、物の名が不明の行を含む「中」の対。例ごとに独立した表。
渡し方: 手（期待の欄を名詞句のまま手で渡す）と 問いの読み v0。
数える物: 行ごとの読み（物・先・日）と表への入り方、表の件数（記録・再提示・取り消し）、問いごとの答え・根拠・開いた行、
  正しい答えとの照らし（一致・混入＝別の入れ物の物が答えに入った・取りこぼし＝正しい物が答えに無い）、開くべき行の余分・取りこぼし。
手で置いた値: 材料の文、期待、正しい答え、開くべき行。乱数なし。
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
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402

VERSION = "先の縮みの衝突 v0"

QS_NAKA = [("鉢の中・物", "9日に鉢の中に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢の中", 日=9))),
           ("籠の中・物", "9日に籠の中に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="籠の中", 日=9))),
           ("鉢の中・有無", "9日に鉢の中に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="鉢の中", 日=9)))]
QS_BARE = [("鉢・物", "9日に鉢に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢", 日=9))),
           ("籠・物", "9日に籠に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="籠", 日=9))),
           ("鉢・有無", "9日に鉢に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="鉢", 日=9)))]
# 例: (文, 問い, {問いの名: (正しい物の集合, 開くべき行)})
CASES = {
    "中の対": (["9日に、鉢の中へ本を入れた。", "9日に、籠の中へ皿を入れた。"], QS_NAKA,
              {"鉢の中・物": (["本"], []), "籠の中・物": (["皿"], []), "鉢の中・有無": (["本"], [])}),
    "中を除いた対": (["9日に、鉢へ本を入れた。", "9日に、籠へ皿を入れた。"], QS_BARE,
                  {"鉢・物": (["本"], []), "籠・物": (["皿"], []), "鉢・有無": (["本"], [])}),
    "中の対・逆順": (["9日に、籠の中へ皿を入れた。", "9日に、鉢の中へ本を入れた。"], QS_NAKA,
                  {"鉢の中・物": (["本"], []), "籠の中・物": (["皿"], []), "鉢の中・有無": (["本"], [])}),
    "中の対・物の名が不明": (["9日に、鉢の中へ何かを入れた。", "9日に、籠の中へ皿を入れた。"], QS_NAKA,
                        {"鉢の中・物": ([], [1]), "籠の中・物": (["皿"], []), "鉢の中・有無": ([], [1])}),
}


def things(ans):
    if isinstance(ans, list):
        return [x for x in ans if x is not None]
    if isinstance(ans, dict):
        return [x for x in (ans.get("物") or []) if x is not None]
    return []


def run(parse):
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 例={})
    tot = {a: dict(問い=0, 一致=0, 混入=0, 取りこぼし=0, 開くべき=0, 開いた=0, 余分=0, 開く取りこぼし=0) for a in ("手", "問いの読み")}
    for case, (lines, qs, truth) in CASES.items():
        L, rows = X.build(parse, lines)
        one = dict(行=rows, 件数=L.count(), 問い={})
        all_things = {t for v in truth.values() for t in v[0]} | {x["読み"]["物"] for x in rows if x["読み"]["物"]}
        for name, s, want in qs:
            right, need = truth[name]
            qr = Q.read_q(parse(s))
            arms = dict(手=dict(欄=want["欄"], 値=dict(want["値"])), 問いの読み=dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None)
            one["問い"][name] = dict(正しい物=right, 開くべき=need, 観測=qr)
            for a, q in arms.items():
                if q is None:
                    got = dict(答え=None, 根拠=[], 開いた=[])
                elif q["欄"] == "有無":
                    ref = X.refer(L, rows, q)
                    got = dict(答え=dict(有無=ref["答え"], 物=ref["物"]), 根拠=ref["根拠"], 開いた=[int(r.split("-")[-1]) for r in ref["根拠"] if ref["判断"] == "a"])
                else:
                    an = Q.answer(L, rows, q)
                    got = dict(答え=an["表からの回答"], 根拠=[], 開いた=an["開いた"])
                th = things(got["答え"])
                mixed = sorted(set(th) - set(right))
                missed = sorted(set(right) - set(th))
                sc = E.score(got["開いた"], need, [])
                one["問い"][name][a] = dict(問い=q, **got, 混入=mixed, 取りこぼし=missed, 開く余分=sc["余分"], 開く取りこぼし=sc["取りこぼし"])
                t = tot[a]
                t["問い"] += 1
                t["一致"] += not mixed and not missed and not sc["余分"] and not sc["取りこぼし"]
                t["混入"] += bool(mixed)
                t["取りこぼし"] += bool(missed)
                t["開くべき"] += len(need)
                t["開いた"] += len(got["開いた"])
                t["余分"] += len(sc["余分"])
                t["開く取りこぼし"] += len(sc["取りこぼし"])
            one["ほかの物"] = sorted(all_things)
        res["例"][case] = one
    res["合計"] = tot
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
    for case, v in res["例"].items():
        w(dict(例=case, 行=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in v["行"]], 件数=v["件数"]))
        for name, y in v["問い"].items():
            for a2 in ("手", "問いの読み"):
                z = y[a2]
                w(dict(例=case, 問い=name, 渡し方=a2, 先=None if z["問い"] is None else z["問い"]["値"]["先"], 答え=z["答え"], 根拠=z["根拠"],
                       開いた=z["開いた"], 混入=z["混入"], 取りこぼし=z["取りこぼし"], 開く余分=z["開く余分"], 開く取りこぼし=z["開く取りこぼし"]))
    w(dict(合計=res["合計"]))


if __name__ == "__main__":
    main()
