"""刻みの波の重なりの虚部の符号が、記録が問いより前か後かを示す範囲（研究担当 #1029、測る側の claude、開発用の点検）。

  python tools/kotoyui_sign_range_run.py --out 出力.json [--words 語.json] [--far 300]

387 節で、刻みの波（i49zzzzz_time_clock.Line、速い 15 本）の重なりの虚部の符号が、例の範囲（ずれ 9 日まで）で
記録が問いの日より前なら負、後なら正だった。その符号がどこまで通用するかを、既存の読み出しのまま測る。
答えを選ぶ所には入れない（観測だけ）。
差 = 問いの日 − 記録の日。差が正（記録が前）なら期待は「負」、差が負（記録が後）なら期待は「正」、差 0 は「ほぼ0」。
判定: 虚部の絶対値が THETA 以下なら「ほぼ0」、それより大きければ符号で「負」「正」。
本体: 物 1 つを場所 1 つに 1 回だけ記録（記録の日 BASE）、差 −FAR〜+FAR の各日に問う。
小さな対照:
  基準日   記録の日を 50・1000 に替える（他は本体と同じ）。
  地点     記録の場所を鞄に替える。
  背景あり 本体の記録に加え、同じ物を鞄に（記録の日 + 6）記録した波で、入れ物A の虚部を読む（387 節の例二の形）。
各差で、記録の無い場所の虚部（雑音）も残す。
手で置いた値: THETA = 0.05（D 2048 の 1/√D ≈ 0.022 の約 2 倍。測る前に決めた）。BASE = 1。FAR の既定 300。刻みの波は 323 節の「速い」。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49zzzzz_time_clock as C  # noqa: E402
import numpy as np  # noqa: E402

VERSION = "虚部の符号の通用範囲 v0.1"
THETA = 0.05
BASE = 1
NOISE = "（記録の無い場所）"


def turn(m, item, place, day):
    """重なりの (実部, 虚部)。387 節の wave_read と同じ式。"""
    w = m.waves.get(m._k(day))
    key = C.sym(item, m.d) * m._c(day)
    v = np.vdot(key * C.sym(place, m.d), w) / m.d
    return round(float(np.real(v)), 4), round(float(np.imag(v)), 4)


def cls(im):
    return "ほぼ0" if abs(im) <= THETA else ("負" if im < 0 else "正")


def expect(diff):
    return "ほぼ0" if diff == 0 else ("負" if diff > 0 else "正")


def sweep(names, far, base=BASE, place_key="入れ物A", background=False):
    item, place = names["物"], names[place_key]
    m = C.Line(kind="速い")
    m.put(item, place, base)
    if background:
        m.put(item, names["鞄"], base + 6)
    rows = []
    for diff in range(-far, far + 1):
        q = base + diff
        re, im = turn(m, item, place, q)
        _, nim = turn(m, item, NOISE, q)
        rows.append(dict(差=diff, 実部=re, 虚部=im, 判定=cls(im), 期待=expect(diff), 合う=cls(im) == expect(diff), 雑音の虚部=nim))
    return rows


def summary(rows, lo, hi):
    """差 lo〜hi（両側）の集計。最初に崩れた差（符号の逆転か、ほぼ0 に落ちた所）と、以降の誤り数。"""
    out = {}
    for side, sgn in (("前（差が正）", 1), ("後（差が負）", -1)):
        sel = [r for r in rows if lo <= sgn * r["差"] <= hi]
        sel.sort(key=lambda r: abs(r["差"]))
        bad = [r for r in sel if not r["合う"]]
        first = bad[0] if bad else None
        out[side] = dict(数=len(sel), 誤り=len(bad),
                         逆転=sum(1 for r in bad if r["判定"] != "ほぼ0"), ほぼ0=sum(1 for r in bad if r["判定"] == "ほぼ0"),
                         最初に崩れた差=None if first is None else first["差"], その判定=None if first is None else first["判定"],
                         以降の誤り=None if first is None else sum(1 for r in sel if abs(r["差"]) > abs(first["差"]) and not r["合う"]))
    return out


def run(names, far):
    cases = {"本体": dict(), "基準日50": dict(base=50), "基準日1000": dict(base=1000),
             "地点・鞄": dict(place_key="鞄"), "背景あり": dict(background=True)}
    res = dict(版=VERSION, 刻みの波=C.VERSION, 速さ="速い", D=C.D, THETA=THETA, 範囲=far, 場合={})
    for name, kw in cases.items():
        rows = sweep(names, far, **kw)
        z = [r for r in rows if r["差"] == 0][0]
        res["場合"][name] = dict(条件=kw, 差0=z, 近い範囲=summary(rows, 1, 30), 遠い範囲=summary(rows, 31, far) if far > 30 else None,
                               雑音の虚部の最大=round(max(abs(r["雑音の虚部"]) for r in rows), 4), 行=rows)
    body = {r["差"]: r["虚部"] for r in res["場合"]["本体"]["行"]}
    res["本体との一致"] = {k: max(abs(r["虚部"] - body[r["差"]]) for r in v["行"]) for k, v in res["場合"].items() if k != "本体"}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 入れ物A, 鞄} の実際の語（無ければ記号のまま）")
    ap.add_argument("--far", type=int, default=300)
    a = ap.parse_args()
    names = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄")
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            names.update(json.load(f))
    res = run(names, a.far)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / THETA %s / 出力 sha256 %s\n" % (VERSION, THETA, sha)).encode("utf-8"))
    for k, v in res["場合"].items():
        o.write(("%s 差0 虚部 %s 雑音最大 %s 本体との差 %s\n" % (k, v["差0"]["虚部"], v["雑音の虚部の最大"], res["本体との一致"].get(k, 0))).encode("utf-8"))
        for rng in ("近い範囲", "遠い範囲"):
            if v[rng]:
                for side, s in v[rng].items():
                    o.write(("  %s %s %s\n" % (rng, side, json.dumps(s, ensure_ascii=False))).encode("utf-8"))
    o.write("差 1〜30 の本体の虚部: ".encode("utf-8"))
    o.write((" ".join("%d:%s" % (r["差"], r["虚部"]) for r in res["場合"]["本体"]["行"] if 1 <= r["差"] <= 30) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
