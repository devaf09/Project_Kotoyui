"""聞き返しの入口を台本から抜いて数える（研究担当 #1189、461・462 節の「次に台本を 1 つ外せる箇所」、測る側の claude、開発用、1 回）。

  python tools/kotoyui_ask_entry_run.py --out 出力.json

部品（入口から表へ v0.2 の既定の読み、所在の記録の表 v0.2、437 節の put）は変えない。例ごとに独立した表を作る。
材料は測る側が書いた短い文（小説の文ではない）。日は「N日」で書く（既定の読みが取れる形）。正解は採点だけに使い、読みにも入口にも渡さない。
入口 v0（問いが来た時だけ開く口、物の名が無い行にも開く）:
  問い = {日, 先, 尋ねる欄 = 物}。
  表の答え = 有効な行のうち、入れ物 = 問いの先、日 = 問いの日 の物（有れば並べる）。
  開く行 = 表に入らなかった行のうち、読みの 先 = 問いの先、日 = 問いの日 で、足りない欄が 物 だけの行。
  開いた行ごとに {行・欄 物・日・先} の開いた問いを置く（尋ねる文は作らない。言う事との境界はここ）。
問いの渡し方は 2 つ: 手（日・先・尋ねる欄を手で渡す）と、問いの文を既定の読みで読む（日と先が読めた時だけ、読めなかった
  物・先・日 のうち 物 だけが欠けていれば 物 を尋ねる欄とする。それ以外は開かない）。問いの文は表には入れない。
数える物: 例ごと・渡し方ごとに、開くべき行（採点）・開いた行・余分・取りこぼし・表の答え、境界の行（採点で開くか決めない行）は別に並べる。
診断の読み（P.diag）は 移す・ある の述語だけを拾うので、入れる の文では欄が取れない。今回は既定の読みだけ。
手で置いた値: 材料の文、例の分け方、採点（開くべき行と境界の行）、入口 v0 の条件（先と日の一致、足りない欄が 物 だけ）。乱数なし。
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
import i49_place_ledger as PL  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402

VERSION = "聞き返しの入口 v0"
KEYS = ("物", "元", "先", "日", "実行")

# 例: 文の並び、開くべき行（1 から）、境界の行。問いはどの例も 2日・籠・物。
Q_HAND = dict(日=2, 先="籠", 欄="物")
Q_TEXT = ["2日に籠に入れたのは何？", "2日に籠に何を入れた？"]
CASES = {
    "軸": dict(文=["2日に、何か1つだけ籠に入れた。", "2日に、何か1つだけ鞄に入れた。", "1日に、何か1つだけ籠に入れた。",
                  "2日に、何か1つ籠に入れる予定だった。", "2日には、籠に何も入れなかった。", "何か1つだけ籠に入れた。"],
              開くべき=[1], 境界=[6]),
    "省略": dict(文=["2日に、籠に入れた。"], 開くべき=[1], 境界=[]),
    "明示": dict(文=["2日に、傘を籠に入れた。", "2日に、何か1つだけ鞄に入れた。"], 開くべき=[], 境界=[]),
    "該当なし": dict(文=["2日に、何か1つだけ鞄に入れた。", "1日に、何か1つだけ籠に入れた。"], 開くべき=[], 境界=[]),
    "明示と欠けが同じ先": dict(文=["2日に、傘を籠に入れた。", "2日に、何か1つだけ籠に入れた。"], 開くべき=[], 境界=[2]),
}


def build(readings):
    """readings = [{物・元・先・日・実行}, ...]。表と、各行の入り方。"""
    L, rows = PL.PlaceLedger(), []
    for i, r in enumerate(readings, 1):
        got = P.put(L, "S-%d" % i, r)
        rows.append(dict(行=i, 読み={k: r.get(k) for k in KEYS}, 表=got))
    return L, rows


def entry(L, rows, q):
    """入口 v0。q = {日, 先, 欄} か None。"""
    if q is None:
        return dict(表の答え=[], 開いた=[], 開いた問い=[])
    ans = [dict(ID=x["ID"], 物=x["物"]) for x in L.table()
           if x["状態"] == "有効" and x["入れ物"] == q["先"] and x["日"] == q["日"]]
    opened = [x["行"] for x in rows if x["表"]["結果"] != "記録" and x["表"]["足りない"] == [q["欄"]]
              and x["読み"]["先"] == q["先"] and x["読み"]["日"] == q["日"]]
    return dict(表の答え=ans, 開いた=opened, 開いた問い=[dict(行=i, 欄=q["欄"], 日=q["日"], 先=q["先"]) for i in opened])


def q_from_reading(r):
    """問いの文の読みから問いを作る（日と先が読めて、物だけが欠けた時だけ）。"""
    if r.get("日") is None or r.get("先") in (None, ""):
        return None
    lack = [k for k in ("物", "先", "日") if r.get(k) in (None, "")]
    return dict(日=r["日"], 先=r["先"], 欄="物") if lack == ["物"] else None


def score(got, want, edge):
    got, want, edge = set(got), set(want), set(edge)
    return dict(開くべき=sorted(want), 開いた=sorted(got), 余分=sorted(got - want - edge), 取りこぼし=sorted(want - got),
                境界で開いた=sorted(got & edge), 境界で開かない=sorted(edge - got))


def run_case(c, read, qs):
    L, rows = build([read(s) for s in c["文"]])
    out = dict(行=rows, 件数=L.count(), 渡し方={})
    for name, q in qs:
        e = entry(L, rows, q)
        out["渡し方"][name] = dict(問い=q, 表の答え=e["表の答え"], 開いた問い=e["開いた問い"], 数え=score(e["開いた"], c["開くべき"], c["境界"]))
    return out


def run(parse):
    read = lambda s: LE.read(parse(s))  # noqa: E731
    q_read = []
    for s in Q_TEXT:
        r = read(s)
        q_read.append(dict(文=s, 読み={k: r.get(k) for k in KEYS}, 問い=q_from_reading(r)))
    qs = [("手", Q_HAND)] + [("問いの文 %d" % (i + 1), x["問い"]) for i, x in enumerate(q_read)]
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION, P.VERSION], 問いの文の読み=q_read, 例={})
    tot = {name: dict(開くべき=0, 開いた=0, 余分=0, 取りこぼし=0, 境界で開いた=0) for name, _ in qs}
    for k, c in CASES.items():
        res["例"][k] = run_case(c, read, qs)
        for name, v in res["例"][k]["渡し方"].items():
            for f in tot[name]:
                tot[name][f] += len(v["数え"][f])
    res["合計"] = tot
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]),
                                          hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in res["問いの文の読み"]:
        w(dict(問いの文の読み=x["読み"], 問い=x["問い"]))
    for k, v in res["例"].items():
        w(dict(例=k, 件数=v["件数"], 行の入り方=[[x["行"], x["表"]["結果"], x["表"].get("足りない")] for x in v["行"]]))
        for name, y in v["渡し方"].items():
            w(dict(例=k, 渡し方=name, 表の答え=y["表の答え"], **y["数え"]))
    w(dict(合計=res["合計"]))


if __name__ == "__main__":
    main()
