"""10 行の所在と日付の位置（研究担当 #1122、資料 place_time_position_20261215、測る側の claude、開発用、1 回）。部品は変えない。

  python tools/kotoyui_place_time_position_run.py --lines 資料.json --mask 伏せの表.json --out 出力.json

資料.json = [{"id": 版, "lines": [10 文]}, ...]（前・後・混在）。伏せの表.json = {元の語: 記号}（出力と採点は記号で行う）。
各版を独立の表で読む。3 つの読み方を並べる:
  既定    入口から表へ v0.2（i49_ledger_entry.read）。実行・物・先・日が揃えば表へ（元が在れば移動、無ければ所在の記録）。
  診断    本文から拾った情報で読む: 文の中の最初の 移す・ある を出来事の述語とし（根でなくても）、その語に付く obj/nsubj を物、
          から の obl を元、に・へ の obl（日でない物）を先、その語に付く obl/nmod の 数＋日 を日とする。無ければ文の中の最初の 数＋日 を日とする（日の出所「文の中」）。
          実行はその語に た が付くか。
  手渡し  日・物・元・先・種別を採点側から渡した表（文は読まない。整理済みの記録の対照）。
問い（「今」は 35日目）: 0・6・10・20・35日目。問いの日は採点側から渡す（問いの文の解析で取れた日は観測として別に残す）。
採点（部品にも読みにも渡さない）: 場所だけ合う数、根拠（行と日）まで合う数、適切な不明、誤って記録した行（日・元・先のどれかが違う）。
文ごとの観測: 時の欄 v0.2 の句（数を含む物）の原文・頭・品詞・助詞・掛かる先・掛かり方、既定と診断の読み、表に入ったか。
補助（研究担当の 3 文）: 1 行目の語で「18日目に…」「物Aを18日目に…」「物Aを…へ18日目に…」の 3 文を、観測だけ（問いには使わない）。
手で置いた値: 採点側の表（TRUTH）、問いの日と答え、診断の読みの決まり、出来事の述語の見出し語 2 つ（移す・ある）。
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
import i49_time_slot as TS  # noqa: E402

VERSION = "10 行の所在と日付の位置 v0.1"
EVENT = ("移す", "ある")
# 行ごとの (日, 元, 先)。元が None は所在の記録（4 行目）。資料の 3 版で共通。
TRUTH = {1: (18, "場所B", "鞄"), 2: (4, "場所C", "鞄"), 3: (23, "鞄", "入れ物E"), 4: (1, None, "入れ物A"),
         5: (12, "入れ物A", "入れ物E"), 6: (30, "入れ物E", "入れ物A"), 7: (7, "鞄", "場所B"), 8: (15, "入れ物E", "場所B"),
         9: (3, "入れ物A", "場所C"), 10: (9, "場所B", "入れ物A")}
ASK = [(0, "不明", None), (6, "鞄", (2, 4)), (10, "入れ物A", (10, 9)), (20, "鞄", (1, 18)), (35, "入れ物A", (6, 30))]
QUESTION = "{d}日目、{物}はどこにありましたか？"
HELP = ["18日目に{物}を{B}から鞄へ移しました。", "{物}を18日目に{B}から鞄へ移しました。", "{物}を{B}から鞄へ18日目に移しました。"]


def first_day(toks):
    for a, b in zip(toks, toks[1:]):
        if a[2] == "NUM" and b[1] == "日":
            return int(a[5]) if a[5].isdigit() else LE.KANJI.get(a[5])
    return None


def diag(toks):
    by, kids = {t[0]: t for t in toks}, TS._kids(toks)
    ev = next((t for t in toks if t[1] in EVENT), None)
    out = dict(述語=None, 実行=False, 物=None, 元=None, 先=None, 日=None, 日の出所=None)
    if ev is None:
        return out
    ch = kids.get(ev[0], [])
    out["述語"] = ev[1]
    out["実行"] = any(c[4] == "aux" and c[1] == "た" for c in ch)
    thing = next((c for c in ch if c[4] == "obj"), None) or next((c for c in ch if c[4] == "nsubj"), None)
    out["物"] = LE._phrase(thing, by, kids) if thing else None
    for c in ch:
        if c[4] not in ("obl", "nmod"):
            continue
        d = LE._day(c[0], by, kids)
        if d is not None:
            if out["日"] is None:
                out["日"], out["日の出所"] = d, "述語に付く"
            continue
        if c[4] != "obl":
            continue
        k = LE._case(c, kids)
        if k == "から":
            out["元"] = LE._phrase(c, by, kids)
        elif k in ("に", "へ"):
            out["先"] = LE._phrase(c, by, kids)
    if out["日"] is None:
        d = first_day(toks)
        if d is not None:
            out["日"], out["日の出所"] = d, "文の中"
    return out


def observe(toks):
    by, kids = {t[0]: t for t in toks}, TS._kids(toks)
    rows = []
    for t in toks:
        if t[2] == "NUM":
            h = t
            while h[3] in by and by[h[3]][1] in ("日", "目") or (h[3] in by and h[4] == "compound"):
                h = by[h[3]]
            head = by.get(h[3])
            rows.append(dict(数=t[5], 数の番号=t[0], 句の頭=h[1], 頭の品詞=h[2], 頭の掛かり方=h[4], 掛かる先=head[1] if head else "根",
                             助詞=[c[5] for c in kids.get(h[0], []) if c[4] == "case"]))
    slot = TS.read_line(1, toks)
    return dict(日付の語=rows, 時の欄=[dict(句=s["句"], 頭=s["頭"], 品詞=s["品詞"], 助詞=s["助詞"], 掛かる先=s["掛かる先"], 掛かり方=s["掛かり方"],
                                        候補=s["候補"]) for s in slot["欄"] if "数" in s["形の合図"]],
                根=next((t[1] for t in toks if t[3] == 0), None))


def put(L, rid, r, thing_key="物"):
    lack = [f for f in (thing_key, "先", "日") if r.get(f) in (None, "")] + ([] if r.get("実行") else ["実行"])
    if lack:
        return dict(結果="保留", 足りない=lack)
    if r.get("元"):
        L.move(rid, r[thing_key], r["元"], r["先"], r["日"], rid)
    else:
        L.record(rid, r[thing_key], r["先"], r["日"], rid)
    return dict(結果="記録")


def score(L, thing="物A"):
    out, n = [], dict(場所が合う=0, 根拠まで合う=0, 適切な不明=0)
    for d, want, ev in ASK:
        r = L.at(thing, d)
        got = r["答え"] if r["結果"] == "確定" else r["結果"]
        ok = got == want
        line = [int(x[0].split("-")[-1]) for x in r["根拠"]] if r["根拠"] else []
        days = [x[1] for x in r["根拠"]]
        deep = ok and (ev is None and not r["根拠"] or ev is not None and line == [ev[0]] and days == [ev[1]])
        n["場所が合う"] += ok
        n["根拠まで合う"] += bool(deep)
        n["適切な不明"] += ev is None and got == "不明"
        out.append(dict(問いの日=d, 期待=want, 得た=got, 根拠の行=line, 根拠の日=days, 場所が合う=ok, 根拠まで合う=bool(deep)))
    return out, n


def wrong_rows(L):
    bad = []
    for row in L.table():
        i = int(row["ID"].split("-")[-1])
        day, src, dst = TRUTH[i]
        if (row["日"], row.get("元"), row["入れ物"]) != (day, src, dst):
            bad.append(dict(行=i, 得た=[row["日"], row.get("元"), row["入れ物"]], 正=[day, src, dst]))
    return bad


def run(versions, mask, parse):
    def um(x):
        if isinstance(x, dict):
            return {um(k): um(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [um(v) for v in x]
        if isinstance(x, str):
            for real, s in sorted(mask.items(), key=lambda kv: -len(kv[0])):
                x = x.replace(real, s)
        return x
    real = {v: k for k, v in mask.items()}
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION, TS.VERSION], 版ごと={}, 補助=[], 問いの解析=[])
    hand = PL.PlaceLedger()
    for i, (d, src, dst) in TRUTH.items():
        (hand.move("H-%d" % i, "物A", src, dst, d, "手渡し") if src else hand.record("H-%d" % i, "物A", dst, d, "手渡し"))
    q, n = score(hand)
    res["手渡し"] = dict(問い=q, 数え=n, 誤った記録=wrong_rows(hand))
    for v in versions:
        A, B = PL.PlaceLedger(), PL.PlaceLedger()
        lines = []
        for i, s in enumerate(v["lines"], 1):
            toks = parse(s)
            a = um(LE.read(toks))
            b = um(diag(toks))
            lines.append(dict(行=i, 文=um(s), 観測=um(observe(toks)), 既定=dict(読み={k: a[k] for k in ("主な述語", "実行", "物", "元", "先", "日", "日の出所", "日の掛かり先", "ほかの名詞の日")},
                                                                          表=put(A, "%s-%d" % (v["id"], i), a)),
                              診断=dict(読み=b, 表=put(B, "%s-%d" % (v["id"], i), b))))
        qa, na = score(A)
        qb, nb = score(B)
        res["版ごと"][v["id"]] = dict(行=lines, 既定=dict(問い=qa, 数え=na, 誤った記録=wrong_rows(A), 件数=A.count()),
                                    診断=dict(問い=qb, 数え=nb, 誤った記録=wrong_rows(B), 件数=B.count()))
    for s in HELP:
        s = s.format(物=real.get("物A", "物A"), B=real.get("場所B", "場所B"))
        toks = parse(s)
        res["補助"].append(um(dict(文=s, 観測=observe(toks), 既定=LE.read(toks), 診断=diag(toks))))
    for d, _, _ in ASK:
        s = QUESTION.format(d=d, 物=real.get("物A", "物A"))
        toks = parse(s)
        res["問いの解析"].append(um(dict(文=s, 問いの日=d, 文の中の日=first_day(toks), 観測=observe(toks))))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--mask", required=True, help="{元の語: 記号}")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.lines, encoding="utf-8") as f:
        versions = json.load(f)
    with open(a.mask, encoding="utf-8") as f:
        mask = json.load(f)
    import kotoyui_parser as KP
    res = run(versions, mask, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]), sha)).encode("utf-8"))
    w(dict(手渡し=res["手渡し"]["数え"], 誤った記録=res["手渡し"]["誤った記録"]))
    for vid, v in res["版ごと"].items():
        for arm in ("既定", "診断"):
            w(dict(版=vid, 読み方=arm, 数え=v[arm]["数え"], 件数=v[arm]["件数"], 誤った記録=v[arm]["誤った記録"],
                   問い=[(x["問いの日"], x["得た"], x["根拠の行"], x["根拠の日"]) for x in v[arm]["問い"]]))
        for ln in v["行"]:
            w(dict(版=vid, 行=ln["行"], 根=ln["観測"]["根"], 日付の語=ln["観測"]["日付の語"], 時の欄=ln["観測"]["時の欄"],
                   既定=ln["既定"], 診断=ln["診断"]))
    for h in res["補助"]:
        w(dict(補助=h["文"], 観測=h["観測"], 既定日=h["既定"]["日"], 既定先=h["既定"]["先"], 診断日=h["診断"]["日"], 診断先=h["診断"]["先"]))
    for qq in res["問いの解析"]:
        w(dict(問い=qq["文"], 文の中の日=qq["文の中の日"], 根=qq["観測"]["根"]))


if __name__ == "__main__":
    main()
