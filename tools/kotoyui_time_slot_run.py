"""時の欄 v0.1 の読み出し（研究担当 #1046、測る側の claude、開発用）。

  python tools/kotoyui_time_slot_run.py --out 出力.json [--words 語.json]

例は 392 節の 5 つ（①〜⑤）に、対照 ⑥「右に」⑦「三日後に」⑧「入れ物Aの前に」⑨「三日前に」と、
基準の候補が 2 つ在る ⑩（「1日目に場所Aを開けました。」「3日目に場所Cを片づけました。」「その翌日、物Aを鞄へ移しました。」）を足す。
問いは 392 節の 2 つ（各例の行の後に置き、同じ部品で読む）。
採点側（部品へは渡さない）: 句ごとの期待の役（時・場所・指す語・問い）と期待の基準（無し・行の番号・報告の日・発話の日・問いの中の出来事）。
  候補に残した  = 期待の役が候補に入った。正しく判定 = 候補が期待の役 1 つだけ。余計な候補 = 候補の数 − 残した数。
  基準を候補に残した = 期待の基準が基準の候補に入った。基準の余計な候補 = 基準の候補の数 − 1。
  取りこぼし = 期待の句がどの欄にも無い（句が同じ物を先に探し、無ければ句の終わりが同じ物。問いの「物Aを移した翌日」を「翌日」に当てる為）。
手で置いた値: 採点側の期待の表（下の EXPECT）。部品の手置きの値は intervention/i49_time_slot.py を見る。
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

VERSION = "時の欄の読み出し v0.1"
FIRST = "1日目に{物}を{入}に入れました。"
EXAMPLES = {
    "①": [FIRST, "4日目に{物}を{鞄}へ移しました。"],
    "②": [FIRST, "そこから三日後に{物}を{鞄}へ移しました。"],
    "③": [FIRST, "その翌日、{物}を{鞄}へ移しました。"],
    "④": [FIRST, "5日目の報告です。昨日、{物}を{鞄}へ移しました。"],
    "⑤": ["昨日、{物}を{鞄}へ移しました。"],
    "⑥": [FIRST, "{物}を右に移しました。"],
    "⑦": [FIRST, "三日後に{物}を{鞄}へ移しました。"],
    "⑧": [FIRST, "{物}を{入}の前に移しました。"],
    "⑨": [FIRST, "三日前に{物}を{鞄}へ移しました。"],
    "⑩": ["1日目に{場所A}を開けました。", "3日目に{場所C}を片づけました。", "その翌日、{物}を{鞄}へ移しました。"],
}
QUESTIONS = ["{物}は昨日どこにありましたか？", "{物}を移した翌日、どこにありましたか？"]
COMMON = {"1日目": ("時", None), "入れ物A": ("場所", None), "鞄": ("場所", None)}
EXPECT = {
    "①": {"4日目": ("時", None)},
    "②": {"三日後": ("時", 1), "そこ": ("指す語", 1)},
    "③": {"その翌日": ("時", 1)},
    "④": {"昨日": ("時", "報告の日")},
    "⑤": {"昨日": ("時", "発話の日")},
    "⑥": {"右": ("場所", None)},
    "⑦": {"三日後": ("時", 1)},
    "⑧": {"入れ物Aの前": ("場所", None)},
    "⑨": {"三日前": ("時", "発話の日")},
    "⑩": {"3日目": ("時", None), "その翌日": ("時", 2)},
}
Q_EXPECT = {"昨日": ("時", "発話の日"), "翌日": ("時", "問いの中の出来事"), "どこ": ("問い", None)}


def fill(s, names):
    return s.format(物=names["物"], 入=names["入れ物A"], 鞄=names["鞄"], 場所A=names["場所A"], 場所C=names["場所C"])


def grade(slot_list, expect):
    out = []
    for phrase, (role, base) in expect.items():
        hit = [s for s in slot_list if s["句"] == phrase] or [s for s in slot_list if s["句"].endswith(phrase)]
        if not hit:
            out.append(dict(句=phrase, 期待=role, 取りこぼし=True))
            continue
        s = hit[0]
        kept = role in s["候補"]
        r = dict(句=phrase, 期待=role, 取りこぼし=False, 候補=s["候補"], 候補に残した=kept, 正しく判定=s["候補"] == [role],
                 余計な候補=len(s["候補"]) - (1 if kept else 0), 期待の基準=base)
        b = s.get("基準の候補")
        if b is not None:
            n = len(b["先の出来事"]) + len(b["報告の日"]) + (1 if b["発話の日"] else 0)
            if base is None:
                got = None
            elif isinstance(base, int):
                got = any(e["行"] == base for e in b["先の出来事"])
            elif base == "報告の日":
                got = bool(b["報告の日"])
            elif base == "発話の日":
                got = bool(b["発話の日"])
            else:
                got = False                              # 問いの中の出来事は基準の候補に無い
            r.update(基準を候補に残した=got, 基準の候補の数=n, 基準の余計な候補=n - (1 if got else 0),
                     先の出来事の行=[e["行"] for e in b["先の出来事"]])
        out.append(r)
    return out


def run(names, parse):
    sym = {names[k]: k for k in ("物", "入れ物A", "鞄", "場所A", "場所C")}

    def unmask(t):
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            t = t.replace(real, s)
        return t
    res = dict(版=VERSION, 部品=TS.VERSION, 例={})
    for k, lines in EXAMPLES.items():
        done = []
        for i, s in enumerate(lines, 1):
            done.append(TS.read_line(i, parse(fill(s, names)), done))
        qs = [TS.read_line("問い", parse(fill(q, names)), done) for q in QUESTIONS]
        for r in done + qs:
            for s in r["欄"]:
                s["句"] = unmask(s["句"])
        line_slots = [s for r in done for s in r["欄"]]
        exp = dict(COMMON, **EXPECT[k])
        exp = {p: v for p, v in exp.items() if any(p in unmask(fill(x, names)) for x in lines)}
        res["例"][k] = dict(行=done, 問い=qs, 採点=dict(行=grade(line_slots, exp), 問い=[grade(q["欄"], {p: v for p, v in Q_EXPECT.items() if p in fill(QUESTIONS[i], names)}) for i, q in enumerate(qs)]))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 入れ物A, 鞄, 場所A, 場所C} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    names = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄", 場所A="場所A", 場所C="場所C")
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            names.update(json.load(f))
    import kotoyui_parser as KP
    res = run(names, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, TS.VERSION, sha)).encode("utf-8"))
    tot = dict(期待=0, 取りこぼし=0, 残した=0, 正しく=0, 余計=0)
    for k, e in res["例"].items():
        for part, rows in (("行", e["採点"]["行"]), ("問い1", e["採点"]["問い"][0]), ("問い2", e["採点"]["問い"][1])):
            for r in rows:
                tot["期待"] += 1
                tot["取りこぼし"] += r["取りこぼし"]
                tot["残した"] += r.get("候補に残した", False)
                tot["正しく"] += r.get("正しく判定", False)
                tot["余計"] += r.get("余計な候補", 0)
                o.write((json.dumps(dict(例=k, 部=part, **{x: r[x] for x in r if x not in ("先の出来事の行",)}, 先の行=r.get("先の出来事の行")), ensure_ascii=False) + "\n").encode("utf-8"))
        rep = [x for ln in e["行"] for x in ln["報告の日"]]
        plan = [(ln["行"], p["根"], p["付く語"]) for ln in e["行"] for p in ln["予定か実行か"]]
        o.write((json.dumps(dict(例=k, 報告の日=[(x["行"], x["句"]) for x in rep], 予定か実行か=plan), ensure_ascii=False) + "\n").encode("utf-8"))
    o.write(("合計 " + json.dumps(tot, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
