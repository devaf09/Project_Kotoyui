"""宛先の無い返事を、開いた問いのどれに結ぶかを、既存の部品でどこまで決められるか（研究担当 #1246、487 節の次の候補（2）、測る側の claude、1 回）。

  python tools/kotoyui_ask_unaddressed_run.py --out 出力.json

開いた問いは手で用意する（行 2「缶」の物の品名、行 3「籠」の物）。返事には宛先の ID も対象の正解も渡さない。
4 つの例（先に固定）: ① 開いた問い 1 件で「ボタンだよ」、② 2 件で同じ返事、③ 2 件で「缶の方はボタンだよ」、④ ③の問いの順を逆に。
既存の部品（変えない。規則も足さない）:
  板・新しい方            i49zzzzz_writer_reference.board_run（tie=新しい方）。開いた問いの板。決め手が無ければ一番新しい問い。
  板・決め手が無ければ保留 同じ、tie=保留。
  状況波の宛先            i49zzzzz_situation200.decide（あり）の「宛先」。返事の行と各問いの行の、文字の二つ組の波の近さ。同点は保留。
発話の形: 問いは話し手「私」、返事は「相手」。状況波には「私「…」」「相手「…」」の行で渡す（220 節の形）。
板の候補は入れ物の名（缶・籠）。選んだ候補から開いた問い、開いた問いから表の行への結び（糊）は、この道具の中で手で書いた物（手渡し）。
更新: 選んだ問いが行 2 なら 487 節と同じく訂正で入れる。行 3 は表に無い（保留の行）ので、対象の無い訂正（保留の訂正）に成る。保留なら表は変えない。
後で X3（13日に缶に何を入れましたか）を答える。乱数なし。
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
import i49zzzzz_situation200 as SW  # noqa: E402
import i49zzzzz_writer_reference as WR  # noqa: E402
import kotoyui_ask_followup_run as F  # noqa: E402
import kotoyui_ask_loss_stage2_run as S  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402

VERSION = "宛先の無い返事の結び先 v0"
ME, YOU = "私", "相手"
OPEN = {"缶": dict(行="S-2", 日=13, 先="缶", 文="13日に缶に入れた物は何ですか？"),
        "籠": dict(行="S-3", 日=14, 先="籠", 文="14日に籠に入れた物は何ですか？")}
CASES = {
    "① 1 件・ボタンだよ": (["缶"], "ボタンだよ"),
    "② 2 件・ボタンだよ": (["缶", "籠"], "ボタンだよ"),
    "③ 2 件・缶の方は": (["缶", "籠"], "缶の方はボタンだよ"),
    "④ 2 件・順を逆に・缶の方は": (["籠", "缶"], "缶の方はボタンだよ"),
}
METHODS = ("板・新しい方", "板・決め手が無ければ保留", "状況波の宛先")
VALUE = "ボタン"


def pick(method, opens, reply):
    if method.startswith("板"):
        row = dict(発話=[(ME, OPEN[k]["文"], []) for k in opens] + [(YOU, reply, [])], 候補=sorted(OPEN))
        b = WR.board_run(row, use_q=True, tie="新しい方" if method == "板・新しい方" else "保留")
        got = b["対象"] if b["対象"] in OPEN else None
        return dict(選択=got, 保留=None if got else b["対象"], 候補=[q["候補"] for q in b["残り"]], 絞り=b["絞り"])
    item = dict(id="x", lines=["%s「%s」" % (ME, OPEN[k]["文"]) for k in opens] + ["%s「%s」" % (YOU, reply)], question=reply)
    d = SW.decide(item, "あり")
    ad = d["宛先"]
    got = opens[ad - 1] if ad is not None else None
    return dict(選択=got, 保留=None if got else "同点", 候補=list(opens), 近さ={opens[c - 1]: v for c, v in (d["宛先の近さ"] or {}).items()})


def update(parse, choice):
    L, rows = T.build(parse, S.LEDGER, True)
    if choice is not None:
        o = OPEN[choice]
        L.correct("Q1", VALUE, o["先"], o["日"], "返事 Q1", target=o["行"])
    return dict(X3=F.ask(parse, L, rows, F.TEXT["X3"])["答え"], 件数=L.count())


def run(parse):
    res = dict(版=VERSION, 部品=dict(板=WR.__name__, 状況波=SW.VERSION), 開いた問い=OPEN, 例={},
               境=dict(手渡し=["開いた問い（文と、指す行）", "選んだ候補から開いた問いと表の行への結び", "返事の値 ボタン", "訂正で入れる決め"],
                      自力=["板と状況波が、宛先の無い返事から候補を選ぶ所"], 作らない=["実際の発話", "返事の文の読み（値の取り出し）"]))
    for name, (opens, reply) in CASES.items():
        one = {}
        for m in METHODS:
            p = pick(m, opens, reply)
            one[m] = dict(p, 後=update(parse, p["選択"]))
        res["例"][name] = dict(開いた順=opens, 返事=reply, 方式=one)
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
    for name, v in res["例"].items():
        for m, y in v["方式"].items():
            w(dict(例=name, 方式=m, **{k: y.get(k) for k in ("選択", "保留", "候補", "絞り", "近さ")}, X3=y["後"]["X3"], 件数=y["後"]["件数"]))


if __name__ == "__main__":
    main()
