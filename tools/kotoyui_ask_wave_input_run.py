"""状況波の宛先に、対象を区別できる入力が届いているかの切り分け（研究担当 #1256、測る側の claude、1 回）。

  python tools/kotoyui_ask_wave_input_run.py --out 出力.json

部品は 220 節の状況波（i49zzzzz_situation200.decide の「あり」の宛先）のまま。文字の二つ組・1024 次元も既存のまま。
語別の調整・閾値の追加・表の更新は無し。選択だけを数える。
問いの文型と日をそろえる: 缶 = 「13日に缶に入れた物は何ですか？」、籠 = 「13日に籠に入れた物は何ですか？」。違いは 1 字だけ。
問いの順: 缶・籠 と 籠・缶。返事（先に固定）: 「缶の方はボタンだよ」「籠の方はボタンだよ」「缶に入れたのはボタンだよ」「籠に入れたのはボタンだよ」「ボタンだよ」。
行の形は 489 節と同じ（「私「…」」「相手「…」」）。
返す物: 候補ごとの共通の二つ組（i49zzzzz_reread_context.grams、行全体）・近さ・差、選択、
  両方正しく反転した対（缶版で缶、籠版で籠）、順への依存（作りの確かめ: 近さは行ごとに別々なので、順を逆にしても変わらない見込み）。
489・491・493 節の 9 種とは問いの日が違うので、数を並べない。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49zzzzz_reread_context as RC  # noqa: E402
import i49zzzzz_situation200 as SW  # noqa: E402

VERSION = "状況波に届く入力の切り分け v0"
ME, YOU = "私", "相手"
Q = {"缶": "13日に缶に入れた物は何ですか？", "籠": "13日に籠に入れた物は何ですか？"}
ORDERS = {"缶・籠": ["缶", "籠"], "籠・缶": ["籠", "缶"]}
REPLIES = {"缶の方は": ("缶の方はボタンだよ", "缶"), "籠の方は": ("籠の方はボタンだよ", "籠"),
           "缶に入れたのは": ("缶に入れたのはボタンだよ", "缶"), "籠に入れたのは": ("籠に入れたのはボタンだよ", "籠"),
           "手掛かりなし": ("ボタンだよ", None)}
PAIRS = {"の方は": ("缶の方は", "籠の方は"), "に入れたのは": ("缶に入れたのは", "籠に入れたのは")}


def line(who, text):
    return "%s「%s」" % (who, text)


def one(order, reply):
    lines = [line(ME, Q[k]) for k in order] + [line(YOU, reply)]
    d = SW.decide(dict(id="x", lines=lines, question=reply), "あり")
    near = {order[c - 1]: v for c, v in (d["宛先の近さ"] or {}).items()}
    g_r = RC.grams(lines[-1])
    shared = {k: sorted(RC.grams(line(ME, Q[k])) & g_r) for k in order}
    v = sorted(near.values(), reverse=True)
    pick = order[d["宛先"] - 1] if d["宛先"] is not None else None
    return dict(選択=pick, 近さ=near, 差=round(v[0] - v[1], 6) if len(v) > 1 else None, 共通の二つ組=shared,
                共通の数={k: len(s) for k, s in shared.items()})


def run():
    res = dict(版=VERSION, 部品=SW.VERSION, 問い=Q, 例={}, 対={}, 順への依存={})
    for rname, (reply, right) in REPLIES.items():
        res["例"][rname] = dict(返事=reply, 名指し=right, 順={o: one(ks, reply) for o, ks in ORDERS.items()})
    for pname, (a, b) in PAIRS.items():
        res["対"][pname] = {o: dict(選択=[res["例"][a]["順"][o]["選択"], res["例"][b]["順"][o]["選択"]],
                                    両方正しく反転=res["例"][a]["順"][o]["選択"] == "缶" and res["例"][b]["順"][o]["選択"] == "籠")
                           for o in ORDERS}
    for rname, v in res["例"].items():
        x, y = v["順"]["缶・籠"], v["順"]["籠・缶"]
        res["順への依存"][rname] = dict(選択が変わる=x["選択"] != y["選択"], 近さが変わる=x["近さ"] != y["近さ"])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = run()
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for rname, v in res["例"].items():
        for o_, y in v["順"].items():
            w(dict(返事=rname, 順=o_, **y))
    w(dict(対=res["対"]))
    w(dict(順への依存=res["順への依存"]))


if __name__ == "__main__":
    main()
