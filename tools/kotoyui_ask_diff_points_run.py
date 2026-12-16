"""広く拾った後、どの点だけ確かめればよいかを、点ごとの差として残す（研究担当 #1326、測る側の claude、1 回）。

  python tools/kotoyui_ask_diff_points_run.py --out 出力.json

本体と保存の形は変えない。初報 1 つ × 後の報 8 つ = 8 組。1 組ごとに独立に 2 文で表を作る。
既存の 5 組に、時の句だけ替えた 2 組（早朝、日だけ）と、初報そのままの再掲 1 組を足した。
点: 中心の語・付く語（原文の解析から。別枠）、時の句と時刻の語（時の欄から。別枠・未接続）、日・先（読みから）。
点ごとの差の値: 同じ / 違う / 初報に無い / 後の報に無い / 両方に無い。欠けは向きを残す。
時の比べ方は 2 つ残す:
  句の文字: 時の候補の句の文字をそのまま比べる。
  時刻の語: 句の頭が数を直に持つ語（日 の側）なら、時刻の語は「無い」とする（道具側の決め。手置き）。そうでなければ頭の見出し語。
差の並び（署名）で 8 組が何種に分かれるかを、句の文字／時刻の語／時刻の語＋句そのもの、の 3 通りで数える。
関係は名付けない。聞き返しの文も作らない。先 も 1 つの差として並べるだけ。道具は当否を付けない。乱数なし。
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
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "点ごとの差の診断 v0"
DAY = 13
FIRST = R.FIRST
LATERS = dict(R.LATERS)
LATERS["早朝・小さいしおり"] = ("13日の早朝、小さいしおりを封筒に入れた。", "朝と重なり得る（文だけでは決まらない）")
LATERS["日だけ・小さいしおり"] = ("13日、小さいしおりを封筒に入れた。", "時刻は欠け（文だけでは決まらない）")
LATERS["再掲"] = (FIRST, "同じ報の繰り返し")
POINTS = ("中心の語", "付く語", "時の句", "時刻の語", "日", "先")
SIGS = {"句の文字": ("中心の語", "付く語", "時の句", "日", "先"), "時刻の語": ("中心の語", "付く語", "時刻の語", "日", "先")}


def diff(a, b):
    ea, eb = a in (None, [], ""), b in (None, [], "")
    if ea and eb:
        return "両方に無い"
    if ea:
        return "初報に無い"
    if eb:
        return "後の報に無い"
    return "同じ" if a == b else "違う"


def time_points(toks):
    """時の欄の、時の候補の句と、その時刻の語（頭が数を直に持つ語なら無い）。"""
    slots = [s for s in TS.read_line(1, toks)["欄"] if "時" in s["候補"]]
    kids = TS._kids(toks)
    words = []
    for s in slots:
        h = next((t for t in toks if t[1] == s["頭"] and t[4] == s["掛かり方"]), None)
        day_side = h is None or h[2] == "NUM" or any(c[2] == "NUM" for c in kids.get(h[0], []))
        if not day_side:
            words.append(s["頭"])
    return dict(時の句=sorted(s["句"] for s in slots), 頭=[s["頭"] for s in slots], 時刻の語=sorted(words))


def fragments(toks, reading):
    c = R.safe(lambda: R.core(toks)) or {}
    t = R.safe(lambda: time_points(toks))
    return dict(中心の語=c.get("中心の語"), 付く語=c.get("付く語") or [], 時の句=t.get("時の句") or [], 頭=t.get("頭") or [],
                時刻の語=t.get("時刻の語") or [], 日=reading.get("日"), 先=reading.get("先"), 止まった=t.get("止まった") or c.get("止まった"))


def one(parse, later):
    lines = [FIRST, later]
    L, rows = T.build(parse, lines, True)
    out = dict(文=lines, 読み=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows],
               表の行=[[x["ID"], x["物"], x["入れ物"], x["日"], x["種類"], x["状態"]] for x in L.table()])
    thing = rows[0]["読み"]["物"] if rows else None
    at = L.at(thing, DAY) if thing else dict(結果="照会できない", 答え=None, 根拠=[])
    out["完全一致"] = dict(結果=at["結果"], 答え=at["答え"], 根拠=[list(r) for r in at["根拠"]])
    fr = [fragments(parse(s), rows[i]["読み"] if i < len(rows) else {}) for i, s in enumerate(lines)]   # 別枠: 番号 → 原文の解析
    out["原文の断片"] = dict(初報=fr[0], 後の報=fr[1])
    out["差"] = {p: diff(fr[0][p], fr[1][p]) for p in POINTS}
    out["対"] = {p: [fr[0][p], fr[1][p]] for p in POINTS}
    out["同じでない点の数"] = dict(句の文字=sum(out["差"][p] != "同じ" for p in SIGS["句の文字"]), 時刻の語=sum(out["差"][p] != "同じ" for p in SIGS["時刻の語"]))
    return out


def run(parse):
    res = dict(版=VERSION, 解析={k: [list(t) for t in parse(v)] for k, v in dict({"初報": FIRST}, **{k: v[0] for k, v in LATERS.items()}).items()}, 組={}, 数え={})
    for name, (later, want) in LATERS.items():
        v = R.safe(lambda later=later: one(parse, later))
        v["人の想定"] = want
        res["組"][name] = v
    picks = {k: (lambda v, ps=ps: json.dumps([v.get("差", {}).get(p) for p in ps], ensure_ascii=False)) for k, ps in SIGS.items()}
    picks["時刻の語＋句そのもの"] = lambda v: json.dumps([[v.get("差", {}).get(p) for p in SIGS["時刻の語"]], v.get("対", {}).get("時の句")], ensure_ascii=False)
    picks["完全一致（現行）"] = lambda v: json.dumps([v.get("完全一致", {}).get("結果"), v.get("完全一致", {}).get("答え")], ensure_ascii=False)
    for key, pick in picks.items():
        g = {}
        for name, v in res["組"].items():
            g.setdefault(pick(v), []).append(name)
        res["数え"][key] = dict(種類=len(g), 分かれ方=g, 混ざった組=[x for x in g.values() if len(x) > 1])
    return res


def lines_of(res):
    out = [dict(数え={k: dict(種類=v["種類"], 混ざった組=v["混ざった組"]) for k, v in res["数え"].items()})]
    for name, v in res["組"].items():
        out.append(dict(組=name, **{k: v.get(k) for k in ("人の想定", "読み", "完全一致", "差", "対", "同じでない点の数", "止まった") if k in v}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
