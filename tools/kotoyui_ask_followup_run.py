"""物の名を知らないのに名を答える X3 で、品名を尋ねて補う所までが既存の部品でどこまで続くかを数える
（研究担当 #1241、485 節の次の候補（1）、測る側の claude、1 回）。

  python tools/kotoyui_ask_followup_run.py --out 出力.json

材料は 484 節の表の文 6 本（規則1〜3 で読む）。本体の読み・規則・判断は変えない。新しい部品は作らない。
自力（実測）: 品名の要求なし／文で要求（「品名まで知りたいです。」を足す）／手で要求（別枠。要求を渡す先の部品が無い事を記す）。
  自力で尋ねたか = 行 2 を開いたか（入口は保留の行しか開かない。行 2 は記録）。
別枠（手渡し）: 「行 2 の物について尋ねた」状態を手で置き、返事を台本で渡す（返事の読みは作っていない。460 節）。
  返事 1: 宛先が行 2 の問いで値 ボタン。表へは訂正（在る値を替える。対象 S-2）で入れる（先に決めた。補足は対照）。
  返事 2: 無応答。返事 3: 同じ値 ボタン だが、宛先は開いていない別の件（行 3 の物）。表は触らず、外に持つ。
  対照: 返事 1 を補足（新しい記録）で入れる。
  それぞれの後で、物の問い X3・有無の問い X2・対照 X7・別の行の X4 を答え、特徴「小さい」が有効な行に残るか、取り消した行に残るかを出す。
仮の経験: 尋ねた問いに宛先の付いた返事で閉じた時だけ 1 件（447・460 節）。台本で数えた物で、学習の成立とはしない。
実際の発話は作らない（尋ねた事は状態としてだけ置く）。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_loss_stage2_run as S  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402

VERSION = "品名を尋ねて補う所までの続き方 v0"
TEXT = {k: t for (a, t) in S.ASKS for k in [a[0].split(" ")[0]]}
ASKED_TEXT = TEXT["X3"] + "。品名まで知りたいです。"
OPEN_KEY = "行 2 の物"
OTHER_KEY = "行 3 の物"
REPLIES = {
    "返事 1 宛先あり・訂正": dict(宛先=OPEN_KEY, 値="ボタン", 入れ方="訂正"),
    "返事 2 無応答": None,
    "返事 3 別の件に宛てた": dict(宛先=OTHER_KEY, 値="ボタン", 入れ方="訂正"),
    "対照 返事 1 を補足で入れる": dict(宛先=OPEN_KEY, 値="ボタン", 入れ方="補足"),
}


def ask(parse, L, rows, text):
    qr = N.read_q(parse(text), True)
    q = dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None
    if q is None:
        return dict(問い=None, 答え=None, 開いた=[])
    if q["欄"] == "有無":
        ref = X.refer(L, rows, q)
        return dict(問い=q, 答え=dict(有無=ref["答え"], 物=ref["物"]), 開いた=[])
    an = Q.answer(L, rows, q)
    return dict(問い=q, 答え=an["表からの回答"], 開いた=an["開いた"])


def feature(L):
    live = [x for x in L.table() if x["日"] == 13 and x["入れ物"] == "缶"]
    return dict(有効な行に残る=any(x["状態"] == "有効" and "小さい" in str(x["物"]) for x in live),
                取り消した行に残る=any(x["状態"] == "取り消し" and "小さい" in str(x["物"]) for x in live),
                行=[[x["ID"], x["物"], x["状態"]] for x in live])


def after(parse, L, rows):
    return dict(X3=ask(parse, L, rows, TEXT["X3"]), X2=ask(parse, L, rows, TEXT["X2"]), X7=ask(parse, L, rows, TEXT["X7"]),
                X4=ask(parse, L, rows, TEXT["X4"]), 特徴=feature(L), 件数=L.count())


def follow(parse, reply):
    L, rows = T.build(parse, S.LEDGER, True)
    opens = {OPEN_KEY: dict(行="S-2", 欄="物", 日=13, 先="缶", 尋ねた=True, 解消=None)}   # 手で置いた状態
    held, exp, log = [], 0, []
    if reply is not None:
        o = opens.get(reply["宛先"])
        if o is None:
            held.append(dict(reply, 理由="宛先の問いが開いていない"))
            log.append("外に持つ")
        else:
            if reply["入れ方"] == "訂正":
                ok = L.correct("Q1", reply["値"], o["先"], o["日"], "返事 Q1", target=o["行"])
            else:
                ok = L.record("Q1", reply["値"], o["先"], o["日"], "返事 Q1")
            o["解消"] = dict(値=reply["値"], 返事="Q1", 入れ方=reply["入れ方"], 受け入れ=ok)
            exp += 1 if o["尋ねた"] else 0
            log.append(reply["入れ方"])
    return dict(台本=reply, 開いた問い=opens, 外に持つ=held, 仮の経験=exp, 経過=log, 後=after(parse, L, rows))


def run(parse):
    L, rows = T.build(parse, S.LEDGER, True)
    self_ = {}
    for name, text, demand in (("要求なし", TEXT["X3"], None), ("文で要求", ASKED_TEXT, None), ("手で要求（別枠）", TEXT["X3"], "品名")):
        r = ask(parse, L, rows, text)
        self_[name] = dict(文=text, 手で渡した要求=demand, **r, 行2を開いた=2 in r["開いた"],
                           要求を受け取る部品="無い（答え方は要求を見ない）" if demand else "要らない")
    res = dict(版=VERSION, 物差し=T.VERSION, 組="規則1〜3", 自力=self_,
               行2の入り方=rows[1]["表"], 別枠={k: follow(parse, v) for k, v in REPLIES.items()},
               境=dict(実際の発話="作らない（尋ねた事は状態だけ）", 内部の参照="入口が保留の行を開く所まで",
                      手渡し=["尋ねた状態", "返事の値", "返事の宛先", "手で要求（別枠）"]))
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
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for k, v in res["自力"].items():
        w(dict(自力=k, **{s: v[s] for s in ("問い", "答え", "開いた", "行2を開いた", "要求を受け取る部品")}))
    w(dict(行2の入り方=res["行2の入り方"]))
    for k, v in res["別枠"].items():
        w(dict(別枠=k, 外に持つ=v["外に持つ"], 仮の経験=v["仮の経験"], 経過=v["経過"],
               **{q: v["後"][q]["答え"] for q in ("X3", "X2", "X7", "X4")}, 特徴=v["後"]["特徴"], 件数=v["後"]["件数"]))


if __name__ == "__main__":
    main()
