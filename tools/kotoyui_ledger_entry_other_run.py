"""入口から表へ v0.1 を、別の題材で確かめる（研究担当 #1077、測る側の claude、開発用）。部品は変えない。

  python tools/kotoyui_ledger_entry_other_run.py --out 出力.json [--words 語.json]

語: 物は「予備の電池」「電池」（そのまま）。場所の 2 語は伏せて 入れ物E（元）・入れ物F（先）と書く（実際の語は --words の 元・先）。
群（手で渡すのは、種類・記録の ID・訂正の対象の ID だけ）:
  相対表記  A1 記録 R1「初日、予備の電池は{元}に入っていました。」 A2 告知「初日の記録を訂正します。」
            A3 訂正 R2 対象 R1「初日の予備の電池は{先}に入っていました。」 A4 移動 R2「翌日、予備の電池を{元}から{先}へ移しました。」
  数字表記  B1〜B4: 上の 初日 → 1日目、翌日 → 2日目 に置き換えただけ。
  実行の対  P1 移動 R2「電池を{先}へ移したのは2日目です。」（完了） P2 移動 R2「2日目に電池を{先}へ移そうと思います。」（未実行）。どちらも B1 の後。
写し: 相対の訂正（A1 A2 A3）、相対の移動（A1 A4）、数字の訂正（B1 B2 B3）、数字の移動（B1 B4）、完了（B1 P1）、未実行（B1 P2）。
表に入れる条件は 407 節のまま（実行で、物・先・日がそろった時だけ。足りなければ保留。告知は入れない）。
問いの物は、その写しの最初の記録の文から自動で取れた物（取れなければ問わない）。問い: 今・0日目・1日目・2日目。
採点の期待（部品へは渡さない）: LINE_EXPECT（物は「予備の電池」か「電池」のどちらかなら合い、と別々に数える）と ASK_EXPECT。
手で置いた値: 例の文、種類・ID・対象、期待の表。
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
import i49_place_ledger as PL  # noqa: E402

VERSION = "別の題材の小試験 v0.1"
REL = {
    "1": ("記録", "R1", None, "初日、予備の電池は{元}に入っていました。"),
    "2": ("告知", None, None, "初日の記録を訂正します。"),
    "3": ("訂正", "R2", "R1", "初日の予備の電池は{先}に入っていました。"),
    "4": ("移動", "R2", None, "翌日、予備の電池を{元}から{先}へ移しました。"),
}
LINES = {}
for k, (a, b, c, s) in REL.items():
    LINES["A" + k] = (a, b, c, s)
    LINES["B" + k] = (a, b, c, s.replace("初日", "1日目").replace("翌日", "2日目"))
LINES["P1"] = ("移動", "R2", None, "電池を{先}へ移したのは2日目です。")
LINES["P2"] = ("移動", "R2", None, "2日目に電池を{先}へ移そうと思います。")
COPIES = {"相対の訂正": ["A1", "A2", "A3"], "相対の移動": ["A1", "A4"], "数字の訂正": ["B1", "B2", "B3"],
          "数字の移動": ["B1", "B4"], "完了": ["B1", "P1"], "未実行": ["B1", "P2"]}
LINE_EXPECT = {
    "1": dict(先="入れ物E", 日=1, 実行=True), "3": dict(先="入れ物F", 日=1, 実行=True), "4": dict(元="入れ物E", 先="入れ物F", 日=2, 実行=True),
}
LINE_EXPECT = {**{g + k: v for g in "AB" for k, v in LINE_EXPECT.items()},
               "P1": dict(先="入れ物F", 日=2, 実行=True), "P2": dict(先="入れ物F", 日=2, 実行=False)}
THINGS = ("予備の電池", "電池")
ASK = [("今", None), ("0日目", 0), ("1日目", 1), ("2日目", 2)]
ASK_EXPECT = {
    "相対の訂正": {"今": "入れ物F", "0日目": "不明", "1日目": "入れ物F", "2日目": "入れ物F"},
    "相対の移動": {"今": "入れ物F", "0日目": "不明", "1日目": "入れ物E", "2日目": "入れ物F"},
    "数字の訂正": {"今": "入れ物F", "0日目": "不明", "1日目": "入れ物F", "2日目": "入れ物F"},
    "数字の移動": {"今": "入れ物F", "0日目": "不明", "1日目": "入れ物E", "2日目": "入れ物F"},
    "完了": {"今": "入れ物F", "0日目": "不明", "1日目": "入れ物E", "2日目": "入れ物F"},
    "未実行": {"今": "入れ物E", "0日目": "不明", "1日目": "入れ物E", "2日目": "入れ物E"},
}


def run(n, parse):
    sym = {n["元"]: "入れ物E", n["先"]: "入れ物F"}

    def um(x):
        if not isinstance(x, str):
            return x
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            x = x.replace(real, s)
        return x

    def deep(x):
        if isinstance(x, dict):
            return {k: deep(v) for k, v in x.items()}
        if isinstance(x, list):
            return [deep(v) for v in x]
        return um(x)
    read, toks = {}, {}
    for k, (_, _, _, s) in LINES.items():
        t = parse(s.format(元=n["元"], 先=n["先"]))
        toks[k] = deep([[x[0], x[5], x[2], x[3], x[4]] for x in t])
        read[k] = deep(LE.read(t))
    lines = {}
    for k, r in read.items():
        e = LINE_EXPECT.get(k)
        got = None
        if e:
            got = {f: r[f] == v for f, v in e.items()}
            got["物"] = r["物"] in THINGS
        lines[k] = dict(種類=LINES[k][0], 読み=r, 自動で合った=got, 解析=toks[k])
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION], 文=lines, 写し={})
    for c, ks in COPIES.items():
        L = PL.PlaceLedger()
        steps = []
        for k in ks:
            kind, rid, target, _ = LINES[k]
            r = read[k]
            if kind == "告知":
                steps.append(dict(文=k, 結果="表に入れない（告知）"))
                continue
            lack = [f for f in ("物", "先", "日") if r[f] in (None, "")] + ([] if r["実行"] else ["実行"])
            if lack:
                steps.append(dict(文=k, 結果="保留", 足りない=lack))
                continue
            if kind == "記録":
                L.record(rid, r["物"], r["先"], r["日"], k)
            elif kind == "訂正":
                L.correct(rid, r["物"], r["先"], r["日"], k, target=target)
            else:
                L.move(rid, r["物"], r["元"], r["先"], r["日"], k)
            steps.append(dict(文=k, 結果="記録", 根拠=dict(ID=rid, 物=r["物"], 入れ物=r["先"], 日=r["日"], 出典=k)))
        thing = read[ks[0]]["物"]
        ans = []
        for name, d in ASK:
            if not thing:
                ans.append(dict(問い=name, 期待=ASK_EXPECT[c][name], 得た="問えない（物なし）", 一致=False, 根拠=[]))
                continue
            a = L.at(thing, d)
            g = a["答え"] if a["結果"] == "確定" else a["結果"]
            ans.append(dict(問い=name, 期待=ASK_EXPECT[c][name], 得た=g, 一致=g == ASK_EXPECT[c][name], 根拠=a["根拠"]))
        res["写し"][c] = dict(段=steps, 問いの物=thing, 件数=L.count(), 表=[(x["ID"], x["種類"], x["物"], x["入れ物"], x["日"], x["状態"]) for x in L.table()], 問い=ans)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{元, 先} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = {"元": "入れ物E", "先": "入れ物F"}
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            n.update({k: v for k, v in json.load(f).items() if k in n})
    import kotoyui_parser as KP
    res = run(n, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, LE.VERSION, sha)).encode("utf-8"))
    for k, v in res["文"].items():
        r = {x: v["読み"][x] for x in ("主な述語", "実行", "物", "元", "先", "日", "日の出所", "日の掛かり先", "ほかの名詞の日")}
        o.write((json.dumps(dict(文=k, 種類=v["種類"], **r, 自動で合った=v["自動で合った"]), ensure_ascii=False) + "\n").encode("utf-8"))
    for c, v in res["写し"].items():
        o.write((json.dumps(dict(写し=c, 段=v["段"], 問いの物=v["問いの物"], 件数=v["件数"], 表=v["表"]), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(写し=c, 問い=v["問い"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
