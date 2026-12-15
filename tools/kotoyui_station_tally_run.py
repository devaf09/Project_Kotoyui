"""200 行の結果の仮集計: 明示の語の一致の前と後で、再確認の候補がどう減るか（研究担当 #1158 の（2）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_station_tally_run.py --result 450節の出力.json --lines 行.json --check 採点.json --mask 伏せの表.json --out 出力.json

解析は流し直さない。部品も変えない。450 節の生の出力（読み方ごとの 行 と 問い）を読み直すだけ。
候補（443 節の決まりのまま）: 保留の行と、から が在るのに元の無い行のうち、日が問いの日以前か日不明で、根拠の日より後の行。
  根拠の日 = 得た答えの根拠の行の、読みの日の大きい方（答えが 不明・未確定 なら無し）。
明示の語の一致: 行の文に、伏せの表で 物A に当たる元の語のどれかが、そのままの字で入っているか。一致の後 = 候補のうち一致した行だけ。
数える物（読み方ごと・組ごと）: 候補の合計と候補 0 の問い（前・後）、誤答の数と、そのうち正しい根拠の行が候補に残る数（前・後）、
  正答の数と、そのうち候補が付く数（前・後。付けば不要な最後の確認）。照合: 一致の前の候補の数が、450 節の 関わる不足_全部 と同じか。
語は在るが採点の対象の外の行（比喩など）は、行ごとに 読みの欄・表への入り方・足りない欄・どの問いの候補に残るかを出す。
出力と標準出力は記号と行番号と数だけ（文は出さない）。手で置いた値: 一致は字のままの部分一致（活用や言い換えは見ない）。乱数なし。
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
import kotoyui_station_run as ST  # noqa: E402

VERSION = "200 行の仮集計 v0.1"


def word_lines(lines, mask, thing):
    reals = [r for r, s in mask.items() if s == thing]
    return {i + 1 for i, s in enumerate(lines) if any(r in s for r in reals)}


def cands(rows, q, day_of):
    got = q["得た"]
    ev = None if got in ("不明", "未確定") else max((day_of.get(n) for n in q["根拠の行"] if day_of.get(n) is not None), default=None)
    sh = ST.shortlist(rows, "", False)
    return [s["行"] for s in sh if s["日"] is None or (s["日"] <= q["日"] and (ev is None or s["日"] > ev))]


def tally(arm_res, has):
    rows = arm_res["行"]
    day_of = {x["行"]: x["読み"].get("日") for x in rows}
    per, n = [], {}
    for q in arm_res["問い"]:
        before = cands(rows, q, day_of)
        after = [r for r in before if r in has]
        ok = q["得た"] == q["正"]
        g = q.get("正の根拠")
        c = n.setdefault(q["組"], dict(問い=0, 候補の合計_前=0, 候補の合計_後=0, 候補0の問い_前=0, 候補0の問い_後=0,
                                        誤答=0, 誤答で正の根拠が残る_前=0, 誤答で正の根拠が残る_後=0,
                                        正答=0, 正答にも付く_前=0, 正答にも付く_後=0, 照合が合わない問い=0))
        c["問い"] += 1
        c["候補の合計_前"] += len(before)
        c["候補の合計_後"] += len(after)
        c["候補0の問い_前"] += not before
        c["候補0の問い_後"] += not after
        if ok:
            c["正答"] += 1
            c["正答にも付く_前"] += bool(before)
            c["正答にも付く_後"] += bool(after)
        else:
            c["誤答"] += 1
            c["誤答で正の根拠が残る_前"] += g in before
            c["誤答で正の根拠が残る_後"] += g in after
        c["照合が合わない問い"] += len(before) != q["関わる不足_全部"]
        per.append(dict(組=q["組"], 日=q["日"], 正=q["正"], 得た=q["得た"], 正の根拠=g, 候補_前=before, 候補_後=after))
    return per, n


def outside(arm_res, has, targets, per):
    out = []
    for x in arm_res["行"]:
        if x["行"] in has and x["行"] not in targets:
            out.append(dict(行=x["行"], 読み={k: x["読み"].get(k) for k in ST.FIELDS}, 表=x["表"]["結果"], 足りない=x["表"]["足りない"],
                            残る問い=[(p["組"], p["日"]) for p in per if x["行"] in p["候補_後"]]))
    return out


def run(result, lines, check, mask):
    thing = check.get("物", "物A")
    has = word_lines(lines, mask, thing)
    targets = {t["行"] for t in check["対象"]}
    res = dict(版=VERSION, 元の出力=result.get("版"), 語の在る行=len(has), 語の在る対象の行=len(has & targets),
               語の在る対象の外の行=sorted(has - targets), 読み方={})
    for arm, y in result["読み方"].items():
        per, n = tally(y, has)
        res["読み方"][arm] = dict(数え=n, 問い=per, 対象の外=outside(y, has, targets, per))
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
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, sha)).encode("utf-8"))
    w({k: res[k] for k in ("語の在る行", "語の在る対象の行", "語の在る対象の外の行")})
    for arm, y in res["読み方"].items():
        w(dict(読み方=arm, 数え=y["数え"]))
        w(dict(読み方=arm, 対象の外=y["対象の外"]))
        for p in y["問い"]:
            w(dict(読み方=arm, 組=p["組"], 日=p["日"], 正=p["正"], 得た=p["得た"], 正の根拠=p["正の根拠"],
                   候補_前=len(p["候補_前"]), 候補_後=p["候補_後"]))


if __name__ == "__main__":
    main()
