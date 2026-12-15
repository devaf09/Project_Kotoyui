"""455 節の生の出力の読み直し: 間の数をそろえた比べと、上位 6 行の数え直し（研究担当 #1165、測る側の claude、開発用、1 回）。

  python tools/kotoyui_station_board_tally_run.py --board_out 455節の出力.json --check 採点.json --out 出力.json

新しく流さない。語板にも解析にも触らない。455 節の出力（行ごとの 間・比べられる間・首位不一致・元の順位・候補の外）と採点の対象だけを読む。
(a) 上位 6 行の数え直し: 揺れを丸めない分数（首位不一致 ／ 比べられる間）で並べ、境界より上の行数、境界の同点の行数、
    ちょうど 6 行を選ぶ時の困難の数の幅、同点を全部入れた時の行数と困難の数を分けて出す。
(b) 間の数をそろえた比べ: 対象の行のうち間が --gaps（既定 7）の行に限り、困難の行と残りの行で、
    首位不一致の割合の行平均と、元の順位の逆数の行平均（候補の外は 0 として間の数で割る）と、候補の外の数を出す。
    採点の 物 で 物A の移動とそれ以外（展示の移動など）に分けた数も出す。外れ例として、残りの行のうち困難の行の平均より
    逆数の平均が低い行の数と、困難の行のうち残りの平均より高い行の数を出す。
出力は行番号と数だけ。手で置いた値: 間の数 7（#1165 の指定）、候補の外は逆数 0。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction

VERSION = "200 行と語板の揺れの読み直し v0.1"


def frac(r):
    return Fraction(r["首位不一致"], r["比べられる間"]) if r["比べられる間"] else None


def recip(r):
    n = len(r["元の順位"]) + r["候補の外"]
    return sum(1.0 / k for k in r["元の順位"]) / n if n else None


def recount_top(rows, hard, top=6):
    ok = sorted(((frac(r), n) for n, r in rows.items() if frac(r) is not None), key=lambda t: -t[0])
    k = min(top, len(ok))
    cut = ok[k - 1][0]
    above = [n for v, n in ok if v > cut]
    edge = [n for v, n in ok if v == cut]
    need = k - len(above)
    h_above, h_edge = sum(n in hard for n in above), sum(n in hard for n in edge)
    return dict(境界=str(cut), 境界より上の行=above, 境界より上の困難=h_above, 境界の同点の行=edge, 境界の同点の困難=h_edge, 残り枠=need,
                ちょうど6行の困難=[h_above + max(0, need - (len(edge) - h_edge)), h_above + min(need, h_edge)],
                同点を全部入れた行数=len(above) + len(edge), 同点を全部入れた困難=h_above + h_edge)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def group(rows, ids):
    rs = [rows[n] for n in ids]
    return dict(行=len(rs), 首位不一致の割合の平均=mean([float(frac(r)) if frac(r) is not None else None for r in rs]),
                元の順位の逆数の平均=mean([recip(r) for r in rs]), 候補の外=sum(r["候補の外"] for r in rs))


def run(board_out, check, gaps=7):
    rows = {int(k): v for k, v in board_out["行"].items()}
    targets = {t["行"]: t for t in check["対象"]}
    hard = set(board_out["困難の行"]["表に入らない"]) | set(board_out["困難の行"]["誤登録"])
    tg = {n: rows[n] for n in targets}
    res = dict(版=VERSION, 上位の数え直し=recount_top(tg, hard))
    same = sorted(n for n in targets if rows[n]["間"] == gaps)
    h, rest = [n for n in same if n in hard], [n for n in same if n not in hard]
    thing = check.get("物", "物A")
    split = {}
    for name, f in (("物Aの移動", lambda n: targets[n].get("物") == thing), ("それ以外", lambda n: targets[n].get("物") != thing)):
        split[name] = dict(困難=group(rows, [n for n in h if f(n)]), 残り=group(rows, [n for n in rest if f(n)]))
    gh, gr = group(rows, h), group(rows, rest)
    out = dict(間の数=gaps, 困難=gh, 残り=gr, 差_困難から残りを引く={k: (round(gh[k] - gr[k], 4) if gh[k] is not None and gr[k] is not None else None)
                                                          for k in ("首位不一致の割合の平均", "元の順位の逆数の平均")},
               分け=split,
               外れ例=dict(残りで困難の平均より低い行=sum(1 for n in rest if gh["元の順位の逆数の平均"] is not None and recip(rows[n]) < gh["元の順位の逆数の平均"]),
                        困難で残りの平均より高い行=sum(1 for n in h if gr["元の順位の逆数の平均"] is not None and recip(rows[n]) > gr["元の順位の逆数の平均"])),
               対象で間の数が違う行=len(targets) - len(same))
    res["間の数をそろえた比べ"] = out
    return res


def main():
    ap = argparse.ArgumentParser()
    for k in ("board_out", "check", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--gaps", type=int, default=7)
    a = ap.parse_args()
    load = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    res = run(load(a.board_out), load(a.check), a.gaps)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for k in ("上位の数え直し", "間の数をそろえた比べ"):
        o.write((json.dumps({k: res[k]}, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
