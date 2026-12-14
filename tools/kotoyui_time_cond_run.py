"""問いの中の「移した」を基準の条件として残せるか（研究担当 #1052、測る側の claude、開発用）。

  python tools/kotoyui_time_cond_run.py --out 出力.json [--words 語.json]

本文の行（研究担当の対照を 3 行に分けた物）: 「1日目に物Aを入れ物Aへ移しました。」「2日目に手紙を封筒へ移しました。」「4日目に物Aを鞄へ移しました。」
問い（別々に読む）: ①「物Aを移した翌日、どこにありましたか？」②「手紙を移した翌日、どこにありましたか？」
  ③「4日目に物Aを移した翌日、どこにありましたか？」④「物Aは昨日どこにありましたか？」
時の欄 v0.2（i49_time_slot）で、本文の行を順に読み、問いを読む。問いの時の句ごとに、基準の条件（述語・目的語・時の句・原文）と、
条件に合う先の出来事の行を残す。答えには使わない。
採点側（部品へは渡さない）: 期待の行 ①[1, 3] ②[2] ③[3] ④ 条件なし（基準は発話の日）。合った行・余計な行・抜けた行を数える。
手で置いた値: 本文を 3 行に分けた事（研究担当の 1 文を、移す を補って分けた）。期待の表。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import i49_time_slot as TS  # noqa: E402

VERSION = "問いの中の基準の条件の読み出し v0.1"
LINES = ["1日目に{物}を{入}へ移しました。", "2日目に手紙を封筒へ移しました。", "4日目に{物}を{鞄}へ移しました。"]
QUESTIONS = {"①": "{物}を移した翌日、どこにありましたか？", "②": "手紙を移した翌日、どこにありましたか？",
             "③": "4日目に{物}を移した翌日、どこにありましたか？", "④": "{物}は昨日どこにありましたか？"}
EXPECT = {"①": [1, 3], "②": [2], "③": [3], "④": None}


def fill(s, names):
    return s.format(物=names["物"], 入=names["入れ物A"], 鞄=names["鞄"])


def run(names, parse):
    sym = {names[k]: k for k in ("物", "入れ物A", "鞄")}

    def um(t):
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            t = t.replace(real, s)
        return t
    done = []
    for i, s in enumerate(LINES, 1):
        done.append(TS.read_line(i, parse(fill(s, names)), done))
    res = dict(版=VERSION, 部品=TS.VERSION, 行の出来事=[dict(行=d["行"], 出来事=[dict(e, 物=[um(x) for x in e["物"]]) for e in d["出来事"]]) for d in done], 問い={})
    for k, q in QUESTIONS.items():
        r = TS.read_line("問い", parse(fill(q, names)), done)
        times = [s for s in r["欄"] if "時" in s["候補"]]
        conds = [c for s in times for c in s.get("基準の条件", [])]
        got = sorted({e["行"] for c in conds for e in c["条件に合う先の出来事"]})
        want = EXPECT[k]
        g = dict(期待の行=want, 合った行=got, 条件の数=len(conds))
        if want is None:
            g.update(当たり=not conds, 余計な行=got, 抜けた行=[])
        else:
            g.update(当たり=got == want, 余計な行=[x for x in got if x not in want], 抜けた行=[x for x in want if x not in got])
        res["問い"][k] = dict(問い=um(fill(q, names)),
                             時の句=[dict(句=um(s["句"]), 候補=s["候補"], 掛かる先=s["掛かる先"],
                                        基準の条件=[dict(述語=c["述語"], 物=[um(x) for x in c["物"]], 日の句=c["日の句"], 原文=um(c["原文"]),
                                                     合う行=[e["行"] for e in c["条件に合う先の出来事"]]) for c in s.get("基準の条件", [])],
                                        発話の日=s["基準の候補"]["発話の日"], 先の出来事の行=[e["行"] for e in s["基準の候補"]["先の出来事"]]) for s in times],
                             採点=g)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 入れ物A, 鞄} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    names = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄")
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            names.update({k: v for k, v in json.load(f).items() if k in names})
    import kotoyui_parser as KP
    res = run(names, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, TS.VERSION, sha)).encode("utf-8"))
    o.write((json.dumps(dict(行の出来事=res["行の出来事"]), ensure_ascii=False) + "\n").encode("utf-8"))
    for k, v in res["問い"].items():
        o.write((json.dumps(dict(問い=k, 時の句=v["時の句"], 採点=v["採点"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
