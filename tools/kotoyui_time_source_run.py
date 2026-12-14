"""時の欄と報告の経路を、別々に作ったまま同じ文・述語に照らす（研究担当 #1117、測る側の claude、開発用、1 回）。部品は変えない。

  python tools/kotoyui_time_source_run.py --out 出力.json [--words 語.json]

文（物は {物}、人は {人}。実際の語は --words の 物・人）。各文は独立に解析する。採点の答えは道具に渡さない。
  R  報告側の朝  「朝に、{人}は『2日目に{物}を金庫へ移した』と報告しました。」
  E  移動側の朝  「{人}は『2日目の朝に{物}を金庫へ移した』と報告しました。」
  Q  問い        「2日目の朝、{物}はどこにありましたか？」
文ごとに、別々に作った 2 つを並べる:
  時の欄（i49_time_slot v0.2 の read_line）: 句・頭・掛かる先・形の合図・候補（時 / 場所）。
  報告の経路（kotoyui_report_source_run の read_one）: 伝達者・根までの道・出来事（述語・物・場所・日・完了）。
照らし（この道具の中の並べ方だけ）: 時の欄の句ごとに、掛かる先が 出来事の述語 なら「出来事の側」、根までの道の上の語なら「報告の側」、
  どちらでもなければ「どこでもない」。文が問い（終わりが か・？）なら、出来事の側を「問いの時の候補」と呼び替える。
  出来事の場所の欄に、時の欄の句と同じ語が入っていれば「場所に入った時の語」として残す。
手で置いた値: 例の文、照らしの 3 分け、問いの文の見分け（終わりの か・？）。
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
import i49_time_slot as TS  # noqa: E402
import kotoyui_report_source_run as S  # noqa: E402

VERSION = "時の欄と報告の経路の照らし v0.1"
LINES = {
    "R": "朝に、{人}は『2日目に{物}を金庫へ移した』と報告しました。",
    "E": "{人}は『2日目の朝に{物}を金庫へ移した』と報告しました。",
    "Q": "2日目の朝、{物}はどこにありましたか？",
}


def read(toks, text):
    slot = TS.read_line(1, toks)
    rep = S.read_one(toks)
    ev = rep["出来事"]
    path_words = {p["先"] for p in rep["根までの道"]}
    question = text.rstrip().endswith(("か？", "か?", "か。", "？", "?"))
    rows = []
    for s in slot["欄"]:
        if ev and s["掛かる先"] == ev["述語"]:
            side = "問いの時の候補" if question else "出来事の側"
        elif s["掛かる先"] in path_words:
            side = "報告の側"
        else:
            side = "どこでもない"
        rows.append(dict(句=s["句"], 頭=s["頭"], 掛かる先=s["掛かる先"], 掛かり方=s["掛かり方"], 形の合図=s["形の合図"], 候補=s["候補"], 側=side))
    in_place = [r["句"] for r in rows if ev and ev["場所"] and r["頭"] in ev["場所"]]
    return dict(問いの文=question, 時の欄=rows, 報告の経路=dict(伝達者=rep["伝達者"], 原文の報告者の候補=rep["原文の報告者の候補"],
                                                          根までの道=rep["根までの道"], 出来事=ev, 根=rep["根"]),
                場所に入った時の語=in_place)


def run(n, parse):
    sym = {n["物"]: "物A", n["人"]: "人物A"}

    def deep(x):
        if isinstance(x, dict):
            return {deep(k): deep(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [deep(v) for v in x]
        if isinstance(x, str):
            for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
                x = x.replace(real, s)
        return x
    res = dict(版=VERSION, 部品=[TS.VERSION, S.VERSION], 文={})
    for k, s in LINES.items():
        text = s.format(物=n["物"], 人=n["人"])
        toks = parse(text)
        res["文"][k] = deep(dict(解析=[list(t) for t in toks], **read(toks, text)))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 人} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = {"物": "物A", "人": "人物A"}
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            n.update({k: v for k, v in json.load(f).items() if k in n})
    import kotoyui_parser as KP
    res = run(n, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]), sha)).encode("utf-8"))
    for k, v in res["文"].items():
        o.write((json.dumps(dict(文=k, 解析=[(t[0], t[5], t[1], t[2], t[3], t[4]) for t in v["解析"]]), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(文=k, **{x: v[x] for x in ("問いの文", "時の欄", "報告の経路", "場所に入った時の語")}), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
