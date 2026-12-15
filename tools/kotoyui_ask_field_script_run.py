"""欠けた欄の聞き返しを台本で渡して数える（研究担当 #1183、460 節の候補（2）と、その対照の（1）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_ask_field_script_run.py --out 出力.json

解析は使わない。部品（所在の記録の表 v0.2）は変えない。例ごとに独立した表の写しを作る（保存した状態は読まない・書かない）。
#1146 の 4 組のうち A と B（明示の訂正の前と後）、再送、対照の「返事なし」と「再読だけで閉じる」。C・D は宛先を渡さず、測らない。
台本で渡す物: 欠けた欄の開いた問い（行・欄・読めた日・先）、返事の ID と欄の値、B の「食い違い」と「明示の訂正」の印、再読の欄。
  （460 節の仮想の口。入口と返事の読みは作っていないので、ここは全部台本。A の行は物の名が無く、452 節の字の一致では候補に成らない。）
表が実際に処理する物: record・correct の受け入れと、同じ ID の 2 度目の拒み（再提示の数）、at の答え。
仮の経験: 人の返事で開いた問いが閉じた時だけ、返事の ID 1 つで 1 件（447・460 節）。台本で数えた物で、学習の成立とはしない。
答えの言い方: at の根拠の日が問いの日より前なら「最後の確認」、同じ日なら「その日の記録」（表の外の区別。443 節の形）。
日: 昨日 = 1、今朝 = 2。手で置いた値: 例の台本（#1146 の 4 組を記号にした物）、日の数、答えの言い方の分け方。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_place_ledger as PL  # noqa: E402

VERSION = "欠けた欄の聞き返しの台本 v0.1"
DAY = 2


def say(L, thing, day=DAY):
    r = L.at(thing, day)
    ev_day = max((d for _, d in r["根拠"]), default=None)
    form = "不明" if r["結果"] == "不明" else ("未確定" if r["結果"] != "確定" else ("その日の記録" if ev_day == day else "最後の確認"))
    return dict(結果=r["結果"], 答え=r["答え"], 根拠=[list(x) for x in r["根拠"]], 言い方=form)


class Run:
    """1 つの例。表の写しと、開いた問いと、仮の経験。"""

    def __init__(self):
        self.L = PL.PlaceLedger()
        self.L.record("R1", "物A", "鞄", 1, "共通の記録（昨日）")
        self.opens = {}
        self.exp = set()
        self.log = []

    def snap(self):
        return dict(物A=say(self.L, "物A"), 物N=say(self.L, "物N"), 件数=self.L.count(),
                    開いた問い={k: dict(v) for k, v in self.opens.items()}, 仮の経験=len(self.exp))

    def open(self, key, row, field, day, dst):
        self.opens[key] = dict(行=row, 欄=field, 読めた日=day, 先=dst, 尋ねた=False, 解消=None)

    def reread(self, key, value):
        o = self.opens[key]
        if value is None:
            return False
        ok = self.L.record(o["行"], value, o["先"], o["読めた日"], "再読")
        o["解消"] = dict(値=value, 出所="再読")
        self.log.append(dict(段="再読", 受け入れ=ok))
        return True

    def ask(self, key):
        self.opens[key]["尋ねた"] = True

    def reply(self, key, rid, value):
        o = self.opens[key]
        if o["解消"] is not None and o["解消"].get("返事") == rid:
            ok = self.L.record(o["行"] + "-" + rid, value, o["先"], o["読めた日"], "返事 " + rid)
            self.log.append(dict(段="再送", 返事=rid, 受け入れ=ok))
            return
        ok = self.L.record(o["行"] + "-" + rid, value, o["先"], o["読めた日"], "返事 " + rid)
        o["解消"] = dict(値=value, 出所="人の返事", 返事=rid)
        if o["尋ねた"]:
            self.exp.add(rid)
        self.log.append(dict(段="返事", 返事=rid, 受け入れ=ok))

    def correct(self, rid, value, target, dst):
        ok = self.L.correct(rid, value, dst, DAY, "明示の訂正 " + rid, target)
        self.log.append(dict(段="訂正", 返事=rid, 受け入れ=ok))
        return ok


def case_a(resend=False, no_reply=False):
    R = Run()
    R.open("A", "A1", "物", DAY, "入れ物A")
    before = R.snap()
    R.ask("A")
    if not no_reply:
        R.reply("A", "Q1", "物N")
        if resend:
            R.reply("A", "Q1", "物N")
    return dict(台本=dict(開いた問い="A1 の 物", 返事=None if no_reply else "Q1 = 物N", 再送=resend), 前=before, 後=R.snap(), 経過=R.log)


def case_reread():
    R = Run()
    R.open("A", "A1", "物", DAY, "入れ物A")
    before = R.snap()
    R.reread("A", "物N")
    return dict(台本=dict(開いた問い="A1 の 物", 再読="物N", 返事=None), 前=before, 後=R.snap(), 経過=R.log)


def case_b(resend=False):
    R = Run()
    R.L.record("B1", "物A", "入れ物A", DAY, "組の記録（今朝、物A だけ）")
    before = R.snap()
    held = dict(返事="Q2", 値="物N", 印="食い違い", 表へ=False)        # 台本の確認への返事。食い違いの印も台本。表は触らない
    mid = R.snap()
    R.correct("Q3", "物N", "B1", "入れ物A")
    if resend:
        R.correct("Q3", "物N", "B1", "入れ物A")
    R.exp.add("Q3")                                                # 明示の訂正は人の返事で閉じた物として 1 件（仮）
    return dict(台本=dict(記録="B1 = 物A・入れ物A・今朝", 確認の返事="Q2 = 物N（食い違い、表へは入れない）", 訂正="Q3 = 物A ではなく 物N", 再送=resend),
                前=before, 食い違いの後=dict(mid, 外に持つ保留=held), 訂正の後=R.snap(), 経過=R.log)


def run():
    return dict(版=VERSION, 部品=PL.VERSION, 例={
        "A": case_a(), "A・再送": case_a(resend=True), "対照・返事なし": case_a(no_reply=True), "対照・再読だけで閉じる": case_reread(),
        "B": case_b(), "B・訂正の再送": case_b(resend=True)}, 測らない=["C", "D（宛先を渡さず保留）"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = run()
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, PL.VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for k, v in res["例"].items():
        o.write((json.dumps(dict(例=k, **{s: v[s] for s in v if s != "経過"}), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
