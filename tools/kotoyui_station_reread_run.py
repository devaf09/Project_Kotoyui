"""絞った行だけを読み直す模擬（研究担当 #1168 の次期（1）、453 節の候補（1）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_station_reread_run.py --result 450節の出力.json --lines 行.json --check 採点.json --mask 伏せの表.json --out 出力.json

解析は流し直さない。部品も変えない。450 節の生の出力には、各行を 2 つの読み方（既定・診断）で読んだ欄が両方残っている。
「読み直す」= 問いごとに選んだ行だけ、もう一方の読み方の欄を使って表に入れ直し（437 節の put のまま）、同じ問いに答え直す。
  選んだ行の自分の読みが表に入っていて、もう一方の読みも表に入る時は、元の読みのまま（読み直しで記録を書き換えない）。
  選んだ行の自分の読みが保留か、から が在るのに元が無い時だけ、もう一方の読みが表に入る形（物・先・日・実行が揃う）なら差し替える。
選び方は 2 つ:
  (1) 字の一致の後（452 節）: 候補のうち、行の文に 物A の元の語が在る行。
  (2) 欄の欠けだけ（452 節の一致の前）: 候補の全部（443 節の決まり）。
数える物（読み方ごと・選び方ごと・組ごと）: 読み直した行の数、差し替えた行の数、答えが直った問い、壊れた問い（前は合っていて後で違う）、
  後の場所が合う数、根拠まで合う数、行 88 のような対象の外の行が差し替えられたか。照合: 差し替え無しで組み直した表が 450 節の答えと同じか。
出力は記号と行番号と数だけ。手で置いた値: 無し（443・452 節の決まりと 437 節の put のまま）。乱数なし。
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
import i49_place_ledger as PL  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402
import kotoyui_station_tally_run as TL  # noqa: E402

VERSION = "絞った行の読み直しの模擬 v0.1"
OTHER = {"既定": "診断", "診断": "既定"}


def needs(x):
    return x["表"]["結果"] != "記録" or (x["から"] and not x["読み"].get("元"))


def complete(r):
    return all(r.get(f) not in (None, "") for f in ("物", "先", "日")) and bool(r.get("実行"))


def build(rows, swap):
    L = PL.PlaceLedger()
    for x in rows:
        P.put(L, "S-%d" % x["行"], swap.get(x["行"], x["読み"]))
    return L


def answer(L, thing, day):
    r = L.at(thing, day)
    got = r["答え"] if r["結果"] == "確定" else ("不明" if r["結果"] == "不明" else r["結果"])
    return got, [int(x[0].split("-")[-1]) for x in r["根拠"]]


def run(result, lines, check, mask):
    thing = check.get("物", "物A")
    has = TL.word_lines(lines, mask, thing)
    targets = {t["行"] for t in check["対象"]}
    res = dict(版=VERSION, 元の出力=result.get("版"), 読み方={})
    for arm, y in result["読み方"].items():
        rows, other = y["行"], {x["行"]: x for x in result["読み方"][OTHER[arm]]["行"]}
        day_of = {x["行"]: x["読み"].get("日") for x in rows}
        by = {x["行"]: x for x in rows}
        L0 = build(rows, {})
        same = all(answer(L0, thing, q["日"])[0] == q["得た"] for q in y["問い"])
        out = dict(照合_組み直しが450節と同じ=same, 選び方={})
        for sel in ("字の一致の後", "欄の欠けだけ"):
            per, n = [], {}
            for q in y["問い"]:
                cand = TL.cands(rows, q, day_of)
                if sel == "字の一致の後":
                    cand = [c for c in cand if c in has]
                swap = {c: other[c]["読み"] for c in cand if needs(by[c]) and complete(other[c]["読み"])}
                got, ev = answer(build(rows, swap), thing, q["日"])
                ok0, ok1 = q["得た"] == q["正"], got == q["正"]
                deep = ok1 and ((q["正の根拠"] is None and not ev) or ev == [q["正の根拠"]])
                c = n.setdefault(q["組"], dict(問い=0, 読み直した行=0, 差し替えた行=0, 直った=0, 壊れた=0, 場所が合う_前=0, 場所が合う_後=0,
                                                根拠まで合う_後=0, 対象の外を差し替え=0))
                c["問い"] += 1
                c["読み直した行"] += len(cand)
                c["差し替えた行"] += len(swap)
                c["直った"] += (not ok0) and ok1
                c["壊れた"] += ok0 and not ok1
                c["場所が合う_前"] += ok0
                c["場所が合う_後"] += ok1
                c["根拠まで合う_後"] += bool(deep)
                c["対象の外を差し替え"] += sum(1 for s in swap if s not in targets)
                per.append(dict(組=q["組"], 日=q["日"], 正=q["正"], 正の根拠=q["正の根拠"], 得た_前=q["得た"], 根拠_前=q["根拠の行"],
                                得た_後=got, 根拠_後=ev, 読み直した行=len(cand), 差し替えた行=sorted(swap)))
            out["選び方"][sel] = dict(数え=n, 問い=per)
        res["読み方"][arm] = out
    return res


def main():
    ap = argparse.ArgumentParser()
    for k in ("result", "lines", "check", "mask", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    load = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    res = run(load(a.result), load(a.lines), load(a.check), load(a.mask))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for arm, y in res["読み方"].items():
        w(dict(読み方=arm, 照合=y["照合_組み直しが450節と同じ"]))
        for sel, z in y["選び方"].items():
            w(dict(読み方=arm, 選び方=sel, 数え=z["数え"]))
            for p in z["問い"]:
                w(dict(読み方=arm, 選び方=sel, **p))


if __name__ == "__main__":
    main()
