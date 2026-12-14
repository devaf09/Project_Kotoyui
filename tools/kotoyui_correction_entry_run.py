"""訂正と移動の入口の読み出し（研究担当 #1068、測る側の claude、開発用、既存の部品だけ）。

  python tools/kotoyui_correction_entry_run.py --out 出力.json [--words 語.json]

新しい部品は作らない。解析（GiNZA）と時の欄 v0.2 が、次の文から何を取れるかを並べるだけ。
  共通    「1日目、物Aは入れ物Aにありました。」
  訂正側  「1日目の報告を訂正します。」「1日目の物Aは鞄にありました。」
  移動側  「2日目に物Aを入れ物Aから鞄に移しました。」
  問い    「1日目、物Aはどこにありましたか？」「今、物Aはどこにありますか？」
各文: 解析の語の並び（伏せ語に直す）、欄の句（句・頭・候補・合図・掛かる先）、述語、出来事（述語・物・日の句）、
      日を表す語（数＋日）が欄に入ったか（入らなければ、その語の掛かり方）。
採点の期待（部品へは渡さない）: 最新はどちらも鞄。1日目を問うと、訂正側は鞄、移動側は入れ物A。
手で置いた値: 例の文。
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

VERSION = "訂正と移動の入口の読み出し v0.1"
LINES = [
    ("共通", "1日目、{物}は{入}にありました。"),
    ("訂正側 1", "1日目の報告を訂正します。"),
    ("訂正側 2", "1日目の{物}は鞄にありました。"),
    ("移動側", "2日目に{物}を{入}から鞄に移しました。"),
    ("問い 1日目", "1日目、{物}はどこにありましたか？"),
    ("問い 今", "今、{物}はどこにありますか？"),
]


def run(n, parse):
    sym = {n["物"]: "物A", n["入れ物A"]: "入れ物A"}

    def um(t):
        t = str(t)
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            t = t.replace(real, s)
        return t

    def deep(x):
        if isinstance(x, dict):
            return {k: deep(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [deep(v) for v in x]
        return um(x) if isinstance(x, str) else x
    res = dict(版=VERSION, 時の欄=TS.VERSION if hasattr(TS, "VERSION") else "", 文=[])
    for name, s in LINES:
        toks = parse(s.format(物=n["物"], 入=n["入れ物A"]))
        r = TS.read_line(name, toks)
        days = [t for t in toks if t[1] == "日" and any(u[0] == t[0] - 1 and u[2] == "NUM" for u in toks)]
        day_rows = []
        for d in days:
            inside = any("日" in x["句"] for x in r["欄"])
            head = next((t for t in toks if t[0] == d[3]), None)
            day_rows.append(dict(欄に在る=inside, 日の語の掛かり先=um(head[5]) if head else None,
                                 掛かり先の掛かり方=head[4] if head else None))
        res["文"].append(dict(名=name, 解析=deep([list(t) for t in toks]),
                             欄=deep([dict(句=x["句"], 頭=x["頭"], 候補=x["候補"], 合図=x["形の合図"], 掛かる先=x["掛かる先"]) for x in r["欄"]]),
                             述語=deep(r.get("述語")), 出来事=deep(r.get("出来事")), 日の語=day_rows))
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
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, sha)).encode("utf-8"))
    for r in res["文"]:
        o.write((json.dumps(dict(名=r["名"], 解析=[(t[0], t[5], t[2], t[3], t[4]) for t in r["解析"]]), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(名=r["名"], 欄=r["欄"], 述語=r["述語"], 出来事=r["出来事"], 日の語=r["日の語"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
