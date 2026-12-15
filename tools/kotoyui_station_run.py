"""200 行の文章で崩れ方を測る（研究担当 #1153、測る側の提案 #1151、測る側の claude、開発用、1 回）。学習なし、部品は変えない。

  python tools/kotoyui_station_run.py --lines 行.json --check 採点.json --mask 伏せの表.json --out 出力.json

行.json   = [文, ...]（資料の行の順。番号は 1 から。採点の行番号と同じ数え方で PC が写した物）。
採点.json = {"物": "物A",
            "対象": [{"行": n, "日": d, "物": "物A", "元": 記号 か null, "先": 記号}, ...],
            "予定否定": [{"行": n, "種類": "予定" か "否定"}, ...],
            "問い": [{"組": "元の5問" か "補助", "日": d, "答え": 記号 か "不明", "根拠の行": n か null}, ...]}
           採点専用。読みには渡さない（日付も正解も解析には渡さない）。記号は伏せの表の記号。
伏せの表.json = {元の語: 記号}（出力と採点は記号で行う）。

読み方は 2 つ（437 節のまま）: 既定（入口から表へ v0.2）と 診断（文の中の最初の 移す・ある、日は文の中の 数＋日 でも可）。
各読み方で全行を 1 つの表に順に入れる（437 節の put: 実行・物・先・日が揃えば表へ、元が在れば移動、無ければ所在の記録）。
数える物（全行と対象の行を分ける）:
  全行      表に入った行、保留の行（足りない欄ごと）、2 つの読みで表に入るかが食い違った行、日不明の行、物の欠けた行、
            から が在るのに 元 が取れない行、問いの物（物A）の記録に成った行（対象の外の行は「対象の外で物A」として別に数える）。
  対象の行  欄ごと（物・元・先・日・実行）の合う数と欠けた数、誤登録（表に入ったが日・元・先のどれかが違う）。
  予定否定  表に入った数（入れば誤登録）。
  問い      組ごと（元の 5 問・補助）に、場所の合う数・根拠まで合う数・適切な不明。443 節の仮の対応（関わる不足の行が在れば
            「最後の確認」）も並べ、関わる不足の行は、読めた物が 物A でない行を除いた数と除かない数の両方を残す。
  時間      読みと表づくりの秒数。
観測（生の出力だけに残す）: 各行の 2 つの読み（物・元・先・日・実行・日の出所）、表への入り方。
手で置いた値: 437・443 節の物のまま（新しく置いた値は無い。全行と対象の分け方は採点.json から）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49_place_ledger as PL  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402

VERSION = "200 行の崩れ方 v0.1"
FIELDS = ("物", "元", "先", "日", "実行")


def read_all(lines, reader, parse, um, thing):
    L, rows = PL.PlaceLedger(), []
    for i, s in enumerate(lines, 1):
        toks = parse(s)
        r = um(reader(toks))
        kara = any(t[1] == "から" and t[4] == "case" for t in toks)
        got = P.put(L, "S-%d" % i, r)
        rows.append(dict(行=i, 読み={k: r.get(k) for k in ("物", "元", "先", "日", "日の出所", "実行")}, から=kara, 表=got))
    return L, rows


def shortlist(rows, thing, only_thing):
    out = []
    for x in rows:
        r, got = x["読み"], x["表"]
        if only_thing and r.get("物") not in (None, "", thing):
            continue
        if got["結果"] != "記録":
            out.append(dict(行=x["行"], 日=r.get("日"), 足りない=got["足りない"], 物が欠けた="物" in got["足りない"]))
        elif x["から"] and not r.get("元"):
            out.append(dict(行=x["行"], 日=r.get("日"), 足りない=["元（から が在る）"], 物が欠けた=False))
    return out


def whole(rows, other, targets, thing):
    n = dict(行=len(rows), 表に入った=0, 保留=0, 日不明=0, 物の欠け=0, から_元なし=0, 物Aの記録=0, 対象の外で物A=0, 読みの食い違い=0, 足りない欄={})
    for x, y in zip(rows, other):
        r, got = x["読み"], x["表"]
        if got["結果"] == "記録":
            n["表に入った"] += 1
            if r.get("物") == thing:
                n["物Aの記録"] += 1
                n["対象の外で物A"] += x["行"] not in targets
            if x["から"] and not r.get("元"):
                n["から_元なし"] += 1
        else:
            n["保留"] += 1
            for f in got["足りない"]:
                n["足りない欄"][f] = n["足りない欄"].get(f, 0) + 1
        n["日不明"] += r.get("日") is None
        n["物の欠け"] += r.get("物") in (None, "")
        n["読みの食い違い"] += (got["結果"] == "記録") != (y["表"]["結果"] == "記録")
    return n


def targets_score(rows, targets):
    by = {x["行"]: x for x in rows}
    n = {f: dict(合う=0, 欠け=0) for f in FIELDS}
    n["表に入った"], n["誤登録"], bad = 0, 0, []
    for t in targets:
        x = by[t["行"]]
        r = x["読み"]
        truth = dict(物=t.get("物"), 元=t.get("元"), 先=t.get("先"), 日=t.get("日"), 実行=True)
        for f in FIELDS:
            got = bool(r.get(f)) if f == "実行" else r.get(f)
            n[f]["合う"] += got == truth[f]
            n[f]["欠け"] += got in (None, "", False)
        if x["表"]["結果"] == "記録":
            n["表に入った"] += 1
            if (r.get("日"), r.get("元"), r.get("先")) != (truth["日"], truth["元"], truth["先"]):
                n["誤登録"] += 1
                bad.append(dict(行=t["行"], 読み=[r.get("日"), r.get("元"), r.get("先")], 正=[truth["日"], truth["元"], truth["先"]]))
    return n, bad


def plan_neg(rows, items):
    by = {x["行"]: x for x in rows}
    got = [dict(行=it["行"], 種類=it["種類"], 表=by[it["行"]]["表"]["結果"], 実行=bool(by[it["行"]]["読み"].get("実行"))) for it in items]
    return dict(数=len(items), 表に入った=sum(g["表"] == "記録" for g in got), 行=got)


def ask(L, rows, questions, thing):
    out, n = [], {}
    shorts = {k: shortlist(rows, thing, k) for k in (True, False)}
    for q in questions:
        r = L.at(thing, q["日"])
        got = r["答え"] if r["結果"] == "確定" else ("不明" if r["結果"] == "不明" else r["結果"])
        line = [int(x[0].split("-")[-1]) for x in r["根拠"]]
        ok = got == q["答え"]
        deep = ok and ((q.get("根拠の行") is None and not line) or line == [q.get("根拠の行")])
        ev_day = max((d for _, d in r["根拠"]), default=None) if r["結果"] == "確定" else None
        rel = {}
        for k, sh in shorts.items():
            rel[k] = [s["行"] for s in sh if s["日"] is None or (s["日"] <= q["日"] and (ev_day is None or s["日"] > ev_day))]
        form = ("最後の確認" if r["結果"] == "確定" else "不明") if rel[True] else ("回答" if r["結果"] == "確定" else "不明")
        c = n.setdefault(q["組"], dict(問い=0, 場所が合う=0, 根拠まで合う=0, 適切な不明=0, 最後の確認=0, 不要な最後の確認=0))
        c["問い"] += 1
        c["場所が合う"] += ok
        c["根拠まで合う"] += bool(deep)
        c["適切な不明"] += q["答え"] == "不明" and got == "不明"
        c["最後の確認"] += form == "最後の確認"
        c["不要な最後の確認"] += form == "最後の確認" and ok
        out.append(dict(組=q["組"], 日=q["日"], 正=q["答え"], 正の根拠=q.get("根拠の行"), 得た=got, 根拠の行=line, 形=form,
                        関わる不足_物Aでない行を除く=len(rel[True]), 関わる不足_全部=len(rel[False])))
    return out, n


def run(lines, check, mask, parse):
    def um(x):
        if isinstance(x, dict):
            return {um(k): um(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [um(v) for v in x]
        if isinstance(x, str):
            for real, s in sorted(mask.items(), key=lambda kv: -len(kv[0])):
                x = x.replace(real, s)
        return x
    thing = check.get("物", "物A")
    targets = {t["行"] for t in check["対象"]}
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION, P.VERSION], 行の数=len(lines), 読み方={})
    built = {}
    for arm, reader in (("既定", LE.read), ("診断", P.diag)):
        t0 = time.time()
        built[arm] = read_all(lines, reader, parse, um, thing)
        built[arm] += (round(time.time() - t0, 2),)
    for arm, other in (("既定", "診断"), ("診断", "既定")):
        L, rows, sec = built[arm]
        ts, bad = targets_score(rows, check["対象"])
        qs, qn = ask(L, rows, check["問い"], thing)
        res["読み方"][arm] = dict(秒=sec, 全行=whole(rows, built[other][1], targets, thing), 対象=ts, 誤登録の行=bad,
                               予定否定=plan_neg(rows, check.get("予定否定", [])), 問いの数え=qn, 問い=qs, 件数=L.count(), 行=rows)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--check", required=True)
    ap.add_argument("--mask", required=True, help="{元の語: 記号}")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    load = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    lines, check, mask = load(a.lines), load(a.check), load(a.mask)
    import kotoyui_parser as KP
    t0 = time.time()
    parse = KP.make()
    res = run(lines, check, mask, parse)
    res["全体の秒"] = round(time.time() - t0, 2)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]), sha)).encode("utf-8"))
    w(dict(行の数=res["行の数"], 全体の秒=res["全体の秒"]))
    for arm, y in res["読み方"].items():
        w(dict(読み方=arm, 秒=y["秒"], 件数=y["件数"], 全行=y["全行"]))
        w(dict(読み方=arm, 対象=y["対象"], 誤登録の行=y["誤登録の行"]))
        w(dict(読み方=arm, 予定否定=dict(数=y["予定否定"]["数"], 表に入った=y["予定否定"]["表に入った"],
                                     入った行=[g["行"] for g in y["予定否定"]["行"] if g["表"] == "記録"])))
        w(dict(読み方=arm, 問いの数え=y["問いの数え"]))
        for q in y["問い"]:
            w(dict(読み方=arm, **q))


if __name__ == "__main__":
    main()
