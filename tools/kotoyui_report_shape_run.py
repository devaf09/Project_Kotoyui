"""道の形で分ける並べ方の、混ぜ過ぎと分け過ぎを数える（研究担当 #1101、測る側の claude、開発用）。部品も 421・423 節の読みと並べ方も変えない。表と票には入れない。

  python tools/kotoyui_report_shape_run.py --out 出力.json [--words 語.json]

文（物は {物}、人は {人}。実際の語は --words の 物・人。場所は「金庫」、出来事の日は 2日目）:
  P1 ①② 「司書は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。」
  P2 ①   「司書は管理人の『2日目に{物}を金庫へ移した』という報告を伝えました。」（同じ文型で別の人の報告）
  F1 ②   「司書は{人}が2日目に{物}を金庫へ移したと報告したと伝えました。」（P1 と同じ一件を別の形で）
  T1 ③   「{人}は朝に『2日目に{物}を金庫へ移した』と報告しました。」
  T2 ③   「{人}は夕方に『2日目に{物}を金庫へ移した』と報告しました。」（同じ人が別の時に同じ内容）
  --no-ni の時（v0.2）は T1・T2 を「{人}は朝、『…』と報告しました。」「{人}は夕方、『…』と報告しました。」に差し替える。
採点側だけが持つ報告の番号（読みにも並べ方にも渡さない）: P1・F1 は 報1、P2 は 報2、T1 は 報3、T2 は 報4。
文ごと: 421 節の読み（伝達者・原文の報告者の候補・根までの道・出来事）と、423 節の新の並べ方での行。
数える:
  混ぜ過ぎの行  違う報告番号の文が同じ行に入った行。
  分け過ぎの報告  同じ報告番号の文が 2 つ以上の行に割れた報告。
  組ごと（10 組）  外の主体（伝達者）の一致・同じ内容（出来事の印）・同じ行・同じ報告（採点側）を別の欄で。
手で置いた値: 例の文、報告番号、423 節の並べ方の欄。
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kotoyui_report_display_run as D  # noqa: E402
import kotoyui_report_source_run as S  # noqa: E402

VERSION = "道の形の混ぜ過ぎと分け過ぎ v0.2"
LINES = {
    "P1": "司書は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。",
    "P2": "司書は管理人の『2日目に{物}を金庫へ移した』という報告を伝えました。",
    "F1": "司書は{人}が2日目に{物}を金庫へ移したと報告したと伝えました。",
    "T1": "{人}は朝に『2日目に{物}を金庫へ移した』と報告しました。",
    "T2": "{人}は夕方に『2日目に{物}を金庫へ移した』と報告しました。",
}
# v0.2（研究担当 #1104）: ③ の時の語から「に」を除いた版。--no-ni で T1・T2 だけを差し替える。
NO_NI = dict(T1="{人}は朝、『2日目に{物}を金庫へ移した』と報告しました。",
             T2="{人}は夕方、『2日目に{物}を金庫へ移した』と報告しました。")
TRUTH = dict(P1="報1", F1="報1", P2="報2", T1="報3", T2="報4")


def run(n, parse, lines=None):
    lines = lines or LINES
    reads = {k: S.read_one(parse(s.format(物=n["物"], 人=n["人"]))) for k, s in lines.items()}
    rows = D.arrange(reads, True)
    row_of = {k: key for key, ks in rows.items() for k in ks}
    over = {key: ks for key, ks in rows.items() if len({TRUTH[k] for k in ks}) > 1}
    split = {}
    for k, t in TRUTH.items():
        split.setdefault(t, set()).add(row_of[k])
    split = {t: sorted(v) for t, v in split.items() if len(v) > 1}
    pairs = []
    for a, b in itertools.combinations(lines, 2):
        pairs.append(dict(組=[a, b], 外の主体の一致=reads[a]["伝達者"] == reads[b]["伝達者"],
                          同じ内容=D.mark(reads[a]) == D.mark(reads[b]), 同じ行=row_of[a] == row_of[b],
                          同じ報告=TRUTH[a] == TRUTH[b]))
    res = dict(版=VERSION, 読み=S.VERSION, 並べ方=D.VERSION, 文={k: dict(報告番号=TRUTH[k], 読み=r, 行=row_of[k]) for k, r in reads.items()},
               行=rows, 混ぜ過ぎの行=over, 分け過ぎの報告=split, 組=pairs,
               組の数え=dict(同じ行で違う報告=sum(p["同じ行"] and not p["同じ報告"] for p in pairs),
                           違う行で同じ報告=sum(p["同じ報告"] and not p["同じ行"] for p in pairs)),
               報告番号を読みに渡したか=False)
    sym = {n["物"]: "物A", n["人"]: "人物A"}

    def deep(x):
        if isinstance(x, dict):
            return {deep(k): deep(v) for k, v in x.items()}
        if isinstance(x, list):
            return [deep(v) for v in x]
        if isinstance(x, str):
            for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
                x = x.replace(real, s)
        return x
    return deep(res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 人} の実際の語（無ければ記号のまま）")
    ap.add_argument("--no-ni", action="store_true", help="T1・T2 を「に」を除いた版にする（v0.2）")
    a = ap.parse_args()
    lines = dict(LINES, **NO_NI) if a.no_ni else LINES
    n = {"物": "物A", "人": "人物A"}
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            n.update({k: v for k, v in json.load(f).items() if k in n})
    import kotoyui_parser as KP
    parse = KP.make()
    res = run(n, parse, lines)
    res["T1T2の版"] = "にを除いた" if a.no_ni else "に付き"
    sym = {n["物"]: "物A", n["人"]: "人物A"}
    toks = {}
    for k, s in lines.items():
        t = [(x[0], x[5], x[1], x[2], x[3], x[4]) for x in parse(s.format(物=n["物"], 人=n["人"]))]
        toks[k] = t
    res["解析"] = {k: [[(sym.get(c, c) if isinstance(c, str) else c) for c in row] for row in v] for k, v in toks.items()}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, S.VERSION, sha)).encode("utf-8"))
    for k, v in res["文"].items():
        o.write((json.dumps(dict(文=k, 解析=res["解析"][k], **v), ensure_ascii=False) + "\n").encode("utf-8"))
    o.write((json.dumps({k: res[k] for k in ("混ぜ過ぎの行", "分け過ぎの報告", "組の数え")}, ensure_ascii=False) + "\n").encode("utf-8"))
    for p in res["組"]:
        o.write((json.dumps(p, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
