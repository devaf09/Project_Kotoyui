"""報告の出典の並べ方を比べる（研究担当 #1098、測る側の claude、開発用）。部品も 421 節の読みも変えない。表には登録しない。

  python tools/kotoyui_report_display_run.py --out 出力.json [--words 語.json]

421 節の 7 文（D1 D2 Q1 R1 R2 O1 U1）を同じ読み（kotoyui_report_source_run.read_one）で読み、2 つの並べ方を比べる。
  旧  出来事の印（物・場所・日）だけでまとめる（421 節と同じ）。
  新  元の印は保持し、その下を 完了・否定・根までの道の形 で分ける。日が無い文は、日不明どうしを同じ日とみなさず、1 文ずつ別の行にする。
数える（採点の期待は 421 節の期待の表。部品にも読みにも渡さない）:
  混ざった行  期待の違う文が同じ行に入った行の数と、その行の文の数。
  分けられた行  旧で混ざった行のうち、新で期待が 1 つずつの行に分かれた数。
  再伝達の同定  期待が「Q1の再生」の文が、Q1 と同じ行に入ったか（入らなければ同定は残る）。
手で置いた値: 新の分け方の欄（完了・否定・根までの道の形）、日不明を 1 文ずつにする決まり、期待の表。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kotoyui_report_source_run as S  # noqa: E402

VERSION = "報告の出典の並べ方の比べ v0.1"


def mark(r):
    e = r["出来事"]
    return "|".join(str(x) for x in (e["物"], e["場所"], e["日"])) if e else "出来事なし"


def shape(r):
    return "→".join("%s>%s" % (p["掛かり方"], p["先"]) for p in r["根までの道"]) or "根"


def arrange(reads, new):
    rows = {}
    for k, r in reads.items():
        key = mark(r)
        if new:
            e = r["出来事"] or {}
            key = "%s / 完了=%s 否定=%s 道=%s" % (key, e.get("完了"), ",".join(e.get("否定", [])) or "無し", shape(r))
            if e.get("日") is None:
                key += " / 日不明:" + k
        rows.setdefault(key, []).append(k)
    return rows


def score(rows):
    mixed = {key: ks for key, ks in rows.items() if len({S.EXPECT[k] for k in ks}) > 1}
    return dict(行の数=len(rows), 混ざった行=len(mixed), 混ざった行の文=sum(len(v) for v in mixed.values()), 混ざった行の中身=mixed)


def run(n, parse):
    reads = {}
    for k, (kind, s) in S.LINES.items():
        reads[k] = S.read_one(parse(s.format(物=n["物"], 人=n["人"])))
    old, new = arrange(reads, False), arrange(reads, True)
    split = 0
    for ks in score(old)["混ざった行の中身"].values():
        if all(len({S.EXPECT[k] for k in v}) == 1 for v in new.values() if set(v) & set(ks)):
            split += 1
    q1 = next(key for key, v in new.items() if "Q1" in v)
    res = dict(版=VERSION, 読み=S.VERSION, 旧=dict(行=old, **{k: v for k, v in score(old).items() if k != "混ざった行の中身"}),
               新=dict(行=new, **{k: v for k, v in score(new).items() if k != "混ざった行の中身"}),
               分けられた行=split, 再伝達の同定=dict(Q1の行=new[q1], 再生がQ1と同じ行=[k for k in ("R1", "R2") if k in new[q1]]),
               期待=S.EXPECT)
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
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, S.VERSION, sha)).encode("utf-8"))
    for side in ("旧", "新"):
        o.write((json.dumps({side: res[side]}, ensure_ascii=False) + "\n").encode("utf-8"))
    o.write((json.dumps(dict(分けられた行=res["分けられた行"], 再伝達の同定=res["再伝達の同定"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
