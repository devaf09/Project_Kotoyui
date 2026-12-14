"""入口から所在の記録の表への小試験（研究担当 #1074、測る側の claude、開発用）。

  python tools/kotoyui_ledger_entry_run.py --out 出力.json [--words 語.json]

文の解析（GiNZA）を 入口から表へ v0.1 に通し、物・場所・日・実行かを自動で取る。試験側が渡すのは、各文の種類（記録・告知・訂正・移動）、
記録の ID、訂正の対象の ID だけ（手で渡す範囲）。表への記録は、実行で、物・先・日がそろった時だけ。足りなければ保留（表に入れない。訂正なら対象にも触らない）。
文:
  L1 記録 R1 「1日目、物Aは入れ物Aにありました。」
  L2 告知    「1日目の報告を訂正します。」（表に入れない。日の掛かり先だけ見る）
  L3 訂正 R2 対象 R1 「1日目の物Aは鞄にありました。」
  L4 移動 R2 「2日目に物Aを入れ物Aから鞄に移しました。」
  L5 告知    「1日目の報告です。」（反例）
  L6 移動 R2 「2日目に物Aを鞄へ移す予定です。」（反例。予定）
  L7 訂正 R2 対象 R1 「物Aは鞄にありました。」（日が足りない写し）
写し: 訂正（L1 L2 L3）、移動（L1 L4）、反例（L1 L5 L6）、不足（L1 L2 L7）。問い: 今・0日目・1日目・2日目。
採点の期待（部品へは渡さない）: LINE_EXPECT と ASK_EXPECT。
手で置いた値: 例の文、種類・ID・対象、記録に要る欄（実行・物・先・日）。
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

VERSION = "入口から表への小試験 v0.1"
LINES = {
    "L1": ("記録", "R1", None, "1日目、{物}は{入}にありました。"),
    "L2": ("告知", None, None, "1日目の報告を訂正します。"),
    "L3": ("訂正", "R2", "R1", "1日目の{物}は鞄にありました。"),
    "L4": ("移動", "R2", None, "2日目に{物}を{入}から鞄に移しました。"),
    "L5": ("告知", None, None, "1日目の報告です。"),
    "L6": ("移動", "R2", None, "2日目に{物}を鞄へ移す予定です。"),
    "L7": ("訂正", "R2", "R1", "{物}は鞄にありました。"),
}
COPIES = {"訂正": ["L1", "L2", "L3"], "移動": ["L1", "L4"], "反例": ["L1", "L5", "L6"], "不足": ["L1", "L2", "L7"]}
LINE_EXPECT = {
    "L1": dict(物="物A", 先="入れ物A", 日=1, 実行=True),
    "L3": dict(物="物A", 先="鞄", 日=1, 実行=True),
    "L4": dict(物="物A", 元="入れ物A", 先="鞄", 日=2, 実行=True),
    "L6": dict(物="物A", 先="鞄", 日=2, 実行=False),
    "L7": dict(物="物A", 先="鞄", 日=None, 実行=True),
}
ASK = [("今", None), ("0日目", 0), ("1日目", 1), ("2日目", 2)]
ASK_EXPECT = {
    "訂正": {"今": "鞄", "0日目": "不明", "1日目": "鞄", "2日目": "鞄"},
    "移動": {"今": "鞄", "0日目": "不明", "1日目": "入れ物A", "2日目": "鞄"},
    "反例": {"今": "入れ物A", "0日目": "不明", "1日目": "入れ物A", "2日目": "入れ物A"},
    "不足": {"今": "入れ物A", "0日目": "不明", "1日目": "入れ物A", "2日目": "入れ物A"},
}


def run(n, parse):
    sym = {n["物"]: "物A", n["入れ物A"]: "入れ物A"}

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
    read = {k: deep(LE.read(parse(s.format(物=n["物"], 入=n["入れ物A"])))) for k, (_, _, _, s) in LINES.items()}
    lines = {}
    for k, r in read.items():
        e = LINE_EXPECT.get(k)
        got = dict(物=r["物"] == e["物"], 先=r["先"] == e["先"], 日=r["日"] == e["日"], 実行=r["実行"] == e["実行"]) if e else None
        if e and "元" in e:
            got["元"] = r["元"] == e["元"]
        lines[k] = dict(種類=LINES[k][0], 読み=r, 自動で合った=got)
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
            steps.append(dict(文=k, 結果="記録", 物=r["物"], 入れ物=r["先"], 日=r["日"]))
        ans = []
        for name, d in ASK:
            a = L.at("物A", d)
            g = a["答え"] if a["結果"] == "確定" else a["結果"]
            ans.append(dict(問い=name, 期待=ASK_EXPECT[c][name], 得た=g, 一致=g == ASK_EXPECT[c][name], 根拠=a["根拠"]))
        res["写し"][c] = dict(段=steps, 件数=L.count(), 表=[(x["ID"], x["種類"], x["物"], x["入れ物"], x["日"], x["状態"]) for x in L.table()], 問い=ans)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 入れ物A} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = {"物": "物A", "入れ物A": "入れ物A"}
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
        o.write((json.dumps(dict(写し=c, 段=v["段"], 件数=v["件数"], 表=v["表"]), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(写し=c, 問い=v["問い"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
