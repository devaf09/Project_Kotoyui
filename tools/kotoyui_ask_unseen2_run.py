"""先に固定した未見の文で、記録の文の読みの規則 1・2 と問いの読み v0 を数える（研究担当 #1210、470 節の次の候補（2）、測る側の claude、1 回）。

  python tools/kotoyui_ask_unseen2_run.py --out 出力.json

材料（表の文・問い・期待・開くべき行・正しい答え）は、測る側が解析器に通す前にここへ書いて固定した。
記録の文の読みは 2 組: 現状 と 両方（469 節の規則 1・2）。問いの読み v0・入口・表からの回答・部品は変えない。規則の追加なし。
数える物: 行ごとの読み（物・先・日・実行・否定）と表への入り方、現状からの変化（既に読めていた値の退行）、
  問いごと・組ごと・渡し方ごと（手・問いの読み v0）の問いの成立・欄・値、開いた行（参照）・余分（誤参照）・取りこぼし、表からの回答。
  有無の問いには、読めた 先・日 が問いと同じ行の 物・実行・否定 を並べる（表示だけ。答えには使わない）。
正しい答えは表示だけで、判定には使わない。実際の聞き返しの文は作らない。
手で置いた値: 材料の文、期待、開くべき行、正しい答え。乱数なし。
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
import kotoyui_ask_record_rules_run as RR  # noqa: E402

VERSION = "未見の文で規則と問いの読みを数える v0"
ARMS = {"現状": (False, False), "両方": (True, True)}

LEDGER = ["7日には、瓶に何か小さい物を入れた。", "7日、鉢へ何かをそっと入れた。", "8日は籠に何一つ入れなかった。",
          "8日に鞄へ鉛筆を入れるつもりだった。", "8日に、瓶には傘を入れなかった。", "7日に、帽子を籠に入れた。",
          "8日に、鉢の中へも何か入れた。"]
QUESTIONS = [
    ("V1 有無・物の名が不明で実行", "7日に瓶に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="瓶", 日=7)), [1], "有り（物の名は不明）"),
    ("V2 物・物の名が不明で実行", "7日に鉢に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢", 日=7)), [2], "物の名は不明（行 2 を聞き返す）"),
    ("V3 有無・全面の否定", "8日に籠に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="籠", 日=8)), [], "無し"),
    ("V4 有無・予定だけ", "8日に鞄に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="鞄", 日=8)), [], "不明（予定だけ）"),
    ("V5 有無・特定の物だけ否定", "8日に瓶に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="瓶", 日=8)), [], "不明（傘は入れていない）"),
    ("V6 物・先が名詞句", "8日に鉢の中に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢の中", 日=8)), [7], "物の名は不明（行 7 を聞き返す）"),
    ("V7 有無・記録なし", "6日に籠に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="籠", 日=6)), [], "不明（記録なし）"),
    ("V8 物・明示", "7日に籠に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="籠", 日=7)), [], "帽子"),
]


def read_full(toks, r1, r2):
    r = RR.read_rec(toks, r1, r2)
    return r


def run(parse):
    toks = [parse(s) for s in LEDGER]
    qtoks = [(name, parse(s), want, need, truth) for name, s, want, need, truth in QUESTIONS]
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 組={})
    base = None
    for arm, (r1, r2) in ARMS.items():
        reads = [read_full(t, r1, r2) for t in toks]
        L, rows = E.build(reads)
        for x, r in zip(rows, reads):
            x["読み"]["否定"] = list(r.get("否定") or [])
        if base is None:
            base = rows
        changed = []
        for x, b in zip(rows, base):
            diff = {k: [b["読み"][k], x["読み"][k]] for k in x["読み"] if x["読み"][k] != b["読み"][k]}
            if diff:
                changed.append(dict(行=x["行"], 変化=diff, 読めていた値が変わった=sum(v[0] not in (None, "", []) for v in diff.values())))
        one = dict(行=rows, 件数=L.count(), 現状からの変化=changed, 問い={})
        tot = {}
        for name, qt, want, need, truth in qtoks:
            qr = Q.read_q(qt)
            arms = dict(手=dict(欄=want["欄"], 値=dict(want["値"])),
                        問いの読み=dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None)
            one["問い"][name] = dict(正しい答え=truth, 観測=qr)
            for a, q in arms.items():
                got = Q.answer(L, rows, q)
                sc = E.score(got["開いた"], need, [])
                j = Q.judge(q, want)
                same = []
                if q is not None and q["欄"] == "有無":
                    same = [dict(行=x["行"], 物=x["読み"]["物"], 実行=x["読み"]["実行"], 否定=x["読み"]["否定"], 表=x["表"]["結果"])
                            for x in rows if x["読み"]["先"] == q["値"]["先"] and x["読み"]["日"] == q["値"]["日"]]
                one["問い"][name][a] = dict(欄=None if q is None else q["欄"], 判定=j, 表からの回答=got["表からの回答"], 開いた=got["開いた"],
                                           余分=sc["余分"], 取りこぼし=sc["取りこぼし"], 同じ先と日の行=same)
                t = tot.setdefault(a, dict(問い=0, 問いの成立=0, 欄が合う=0, 値が合う=0, 開くべき=0, 開いた=0, 余分=0, 取りこぼし=0))
                t["問い"] += 1
                for k in ("問いの成立", "欄が合う", "値が合う"):
                    t[k] += bool(j[k])
                t["開くべき"] += len(need)
                t["開いた"] += len(got["開いた"])
                t["余分"] += len(sc["余分"])
                t["取りこぼし"] += len(sc["取りこぼし"])
        one["合計"] = tot
        res["組"][arm] = one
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
    for arm, v in res["組"].items():
        w(dict(組=arm, 行=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), {k: x["読み"][k] for k in ("物", "先", "日", "実行", "否定")}]
                         for x in v["行"]], 件数=v["件数"], 現状からの変化=v["現状からの変化"]))
        for name, y in v["問い"].items():
            w(dict(組=arm, 問い=name, 正しい答え=y["正しい答え"], **{k: y[k] for k in ("手", "問いの読み")}))
        w(dict(組=arm, 合計=v["合計"]))


if __name__ == "__main__":
    main()
