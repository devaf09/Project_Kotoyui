"""問いの読み v0 を、係り受けを見る前に固定した未見の言い回しで数え直す（研究担当 #1202、466 節の次の候補（1）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_ask_question_unseen_run.py --out 出力.json

問いの読み v0（465 節）・入口（464 節）・部品は変えない。規則の追加なし。材料（表の文・問いの文・期待・開くべき行・正しい答え）は、
測る側が解析器に通す前にここへ書いて固定した。正しい答えは表示だけに使い、道具の判定には使わない（表は有無の「無し」を持てない）。
数える物: 問いの成立、欄・値、物の問いへの取り違え、表からの回答、開くべき行の開閉（開いた・余分・取りこぼし）。
渡し方は 465 節と同じ 3 つ（手・問いの読み v0・既定のまま）。実際の聞き返しの文は作らない。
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

VERSION = "未見の言い回しの問い v0"

LEDGER = ["5日に、本を鞄に入れた。", "5日に、何かを籠に入れた。", "6日には、鉢に何も入れなかった。",
          "6日に、皿を籠に入れた。", "6日に、鞄にも何か1つ入れた。"]
# (名, 文, 期待, 開くべき行, 正しい答え)。期待の欄「確認」は v0 の外（未対応）。
QUESTIONS = [
    ("U1 有無・行為は明示", "5日に籠に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="籠", 日=5)), [2], "有り（物の名は不明）"),
    ("U2 有無・記録なし", "5日に鉢に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="鉢", 日=5)), [], "不明（記録なし）"),
    ("U3 有無・行わなかった", "6日に鉢に何か入れましたか？", dict(欄="有無", 値=dict(物=None, 先="鉢", 日=6)), [], "無し（行わなかった）"),
    ("U4 物・ものは何", "5日に籠へ入れたものは何ですか", dict(欄="物", 値=dict(物=None, 先="籠", 日=5)), [2], "物の名は不明（行 2 を聞き返す）"),
    ("U5 物・日の後に読点", "6日、鞄に何を入れたの？", dict(欄="物", 値=dict(物=None, 先="鞄", 日=6)), [5], "物の名は不明（行 5 を聞き返す）"),
    ("U6 先・日なし", "本はどこに入れましたか", dict(欄="先", 値=dict(物="本", 先=None, 日=None)), [], "鞄"),
    ("U7 日・のはいつ", "皿を籠に入れたのはいつですか", dict(欄="日", 値=dict(物="皿", 先="籠", 日=None)), [], "6"),
    ("U8 確認（未対応）", "6日に籠に皿を入れましたか", dict(欄="確認", 値=dict(物="皿", 先="籠", 日=6)), [], "はい"),
]


def run(parse):
    L, rows = E.build([LE.read(parse(s)) for s in LEDGER])
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 表の行=rows, 件数=L.count(), 問い={})
    tot = {}
    for name, s, want, need, truth in QUESTIONS:
        toks = parse(s)
        qr = Q.read_q(toks)
        arms = dict(手=dict(欄=want["欄"], 値=dict(want["値"])) if want["欄"] != "確認" else None,
                    問いの読み=dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None,
                    既定のまま=Q.baseline(toks))
        one = dict(文=s, 期待=want, 開くべき=need, 正しい答え=truth, 問いの読みの観測=qr, 渡し方={})
        for arm, q in arms.items():
            a = Q.answer(L, rows, q)
            j = Q.judge(q, want)
            sc = E.score(a["開いた"], need, [])
            one["渡し方"][arm] = dict(問い=q, 表からの回答=a["表からの回答"], 開いた=a["開いた"], 判定=j,
                                    余分=sc["余分"], 取りこぼし=sc["取りこぼし"])
            t = tot.setdefault(arm, dict(問い=0, 問いの成立=0, 欄が合う=0, 値が合う=0, 取り違え=0, 開くべき=0, 開いた=0, 余分=0, 取りこぼし=0))
            t["問い"] += 1
            for k in ("問いの成立", "欄が合う", "値が合う", "取り違え"):
                t[k] += bool(j[k])
            t["開くべき"] += len(need)
            t["開いた"] += len(a["開いた"])
            t["余分"] += len(sc["余分"])
            t["取りこぼし"] += len(sc["取りこぼし"])
        res["問い"][name] = one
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
    w(dict(表の行=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"]] for x in res["表の行"]], 件数=res["件数"]))
    for name, v in res["問い"].items():
        w(dict(問い=name, 観測=v["問いの読みの観測"], 正しい答え=v["正しい答え"]))
        for arm, y in v["渡し方"].items():
            w(dict(問い=name, 渡し方=arm, 欄=None if y["問い"] is None else y["問い"]["欄"], 表からの回答=y["表からの回答"],
                   開いた=y["開いた"], 余分=y["余分"], 取りこぼし=y["取りこぼし"], 判定=y["判定"]))
    w(dict(合計=res["合計"]))


if __name__ == "__main__":
    main()
