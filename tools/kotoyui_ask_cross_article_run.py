"""先頭の記事の問いに、後ろへ足した別の記事の候補がどう混ざるかを、既存の出力の束と点だけで見る診断（研究担当 #1511、測る側の claude、608 節、1 回）。

  python tools/kotoyui_ask_cross_article_run.py --first 先頭の出力.json --later 後続の出力.json --out 出力.json

入力は、候補の範囲の診断（kotoyui_ask_relation_scope_run v1）の出力 2 つ。記事の文も正解の表も読まない。解析はしない（束は入力に残っている物をそのまま使う）。
本体も恒久の記憶も変えない。乱数なし。答えは作らない: 回答はどの問いも「未測定」。選ぶ決まり・しきい値は入れない。
点の付け方は kotoyui_ask_relation_pick_run（594 節）の平らな一致と役つき一致を呼ぶだけ。波の点は使わない。
候補の名 = (記事番号, 行, 述語の位置)。元の記事の元の行へ戻せる。記事をまたぐ対は作らない。範囲は「既に読んだ全体」だけ（つなぐと、前後 1 行ずつが記事の境をまたぐ為）。
初めの確かめ: 先頭の候補の点を付け直し、入力に残っている点と比べる。首位も比べる。合わない物が 1 つでも在れば、出力に「確かめ」を残して、終了コード 1 で終わる。
問いごと・方式ごとに出す物:
  先頭だけ  首位・首位の点・同点の数
  足した後  首位・首位の点・同点の数
  後続      点が 0 より大きい候補（点・合った語）と、首位に入った候補
  入り方    影響なし = 首位が先頭の候補だけ。同点に入った = 先頭の首位が残り、後続が並んだ。首位を取った = 首位が後続の候補だけ
  零点の首位 足した後の首位の点が 0 か（別に数える為の印）
既に決まっている分（作りから出る。根拠に数えない）: 先頭の候補の点は変わらず、順位は同じか下がるだけ。先頭だけの首位が 0 点なら、後続は必ず並ぶか、首位を取る。
手で置いた値: 594 節の物と、後続の記事を 1 本だけ足す事。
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

import kotoyui_ask_relation_pick_run as P  # noqa: E402

VERSION = "別の記事の混ざりの診断 v1"
MODES = P.MODES[:2]
READ = {MODES[0]: P.flat, MODES[1]: P.roled}
KIND = {MODES[0]: "平ら", MODES[1]: "役つき"}
SCOPE = "既に読んだ全体"
NONE, TIED, TOOK = "影響なし", "同点に入った", "首位を取った"
UNMEASURED = P.UNMEASURED


def point(q_bundles, cand, mode):
    """候補の束 1 つの点 = 問いの束のどれかとの重なりの数の、一番大きい値（594 節と同じ）。"""
    f = READ[mode]
    return max((len(f(q) & f(cand)) for q in q_bundles), default=0)


def cands_of(res):
    """1 記事の出力 → [((記事番号, 行, 述語の位置), 束)]（行の順）。"""
    return [((res["記事"], int(r), b["述語の位置"]), b) for r, bs in sorted(res["行ごとの候補"].items(), key=lambda x: int(x[0])) for b in bs]


def top_of(pts):
    """{名: 点} → 首位の点と、首位の名の並び。"""
    best = max(pts.values(), default=0)
    return dict(点=best, 同点の数=sum(v == best for v in pts.values()), 首位=[list(k) for k, v in pts.items() if v == best])


def way(first_names, top):
    """足した後の首位の並び → 入り方。"""
    inside = [tuple(k) in first_names for k in top["首位"]]
    return NONE if all(inside) else TIED if any(inside) else TOOK


def check(article, q, old, m):
    """付け直した点と首位を、入力に残っている物と比べる。→ (点の合った数, 点の合わない名, 首位が同じか)。"""
    kept = {(article, c["行"], c["述語の位置"]): c["点"][m] for c in q["候補"]}
    bad = sorted(k for k in set(kept) | set(old) if kept.get(k) != old.get(k))
    same = {(article, r, p) for r, p in q["範囲"][SCOPE]["首位"][m]} == {tuple(k) for k in top_of(old)["首位"]}
    return len(set(kept) | set(old)) - len(bad), [list(k) for k in bad], same


def run(first, later):
    assert first["記事"] != later["記事"], "同じ記事は足さない"
    a, b = cands_of(first), cands_of(later)
    names = {k for k, _ in a}
    rows, good, bad, tops = [], 0, [], []
    for q in first["問いごと"]:
        row = dict(問い=q["問い"], 回答=UNMEASURED, 方式={})
        for m in MODES:
            old = {k: point(q["問いの束"], c, m) for k, c in a}
            new = {k: point(q["問いの束"], c, m) for k, c in b}
            n, miss, same = check(first["記事"], q, old, m)
            good += n
            bad += [dict(問い=q["問い"], 方式=m, 候補=k) for k in miss]
            tops += [] if same else [dict(問い=q["問い"], 方式=m)]
            before, after = top_of(old), top_of({**old, **new})
            row["方式"][m] = dict(先頭だけ=before, 足した後=after, 入り方=way(names, after), 零点の首位=after["点"] == 0,
                                後続の点の在る候補=[dict(候補=list(k), 点=new[k], 合った語=P.matched(q["問いの束"], c)[KIND[m]]) for k, c in b if new[k] > 0],
                                首位に入った後続=[k for k in after["首位"] if tuple(k) not in names])
        rows.append(row)
    ways = {m: {w: [r["問い"] for r in rows if r["方式"][m]["入り方"] == w] for w in (NONE, TIED, TOOK)} for m in MODES}
    return dict(版=VERSION, 方式=list(MODES), 範囲=SCOPE, 先頭の記事=first["記事"], 後続の記事=later["記事"], 候補の数=dict(先頭=len(a), 後続=len(b)),
                確かめ=dict(点の合った数=good, 点の合わない数=len(bad), 合わない物=bad, 首位の合わない物=tops, 合う=not bad and not tops),
                問いごと=rows, 数え=dict(入り方=ways, 零点の首位={m: [r["問い"] for r in rows if r["方式"][m]["零点の首位"]] for m in MODES}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", required=True)
    ap.add_argument("--later", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = run(*(json.load(open(p, encoding="utf-8")) for p in (a.first, a.later)))
    res["材料の sha256"] = {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("先頭", a.first), ("後続", a.later))}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    o.write((json.dumps(dict(候補の数=res["候補の数"], 確かめ=res["確かめ"]), ensure_ascii=False) + "\n").encode("utf-8"))
    if not res["確かめ"]["合う"]:
        return 1
    o.write((json.dumps(res["数え"], ensure_ascii=False) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
