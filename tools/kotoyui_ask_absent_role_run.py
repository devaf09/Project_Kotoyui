"""語の数を渡さず、表に無い役も聞いた時に、点が在る役の点と重なるかを見る診断（研究担当 #1523、測る側の claude、612 節、1 回）。

  python tools/kotoyui_ask_absent_role_run.py --outs 出力1.json … --replies 返答.json --board 出来事の板の出力.json --out 出力.json

入力は、出来事の板の診断（kotoyui_ask_event_board_run v1）に渡した物のうち --outs と --replies（同じ並び）と、その出力。解析はしない。文は読まない。
板・波・引き方は、出来事の板の道具の関数を呼ぶだけ。持ち方は C波（名つき）、段は初めの読み、範囲は行ごと。本体も恒久の記憶も変えない。乱数なし。
聞く組 = その行の出来事の名 × その行に実際に出る役、の全部。表に答えが在るかは、点を出した後の分けにだけ使う。語の数は渡さない。
組ごとに出す物: 行の中の全部の候補への点の、最高点と、次点との差。最高の候補が表の答えの中か（在る組だけ）。
分け: 在る 1 語／在る 2 語以上／無い。「無い」は板の表に無いという意味で、本文に無い事ではない。
対 = 同じ行の（無い組, 在る組）の全部。無い組の最高点が、在る組の最高点以上の対を数える。
初めの確かめ: 記号に同じ順で番号を付けて波を作り、在る組の「合うか」と「境目の差」が、渡した出力と全部同じかを照らす。1 つでも違えば「確かめ」だけを出して、終了コード 1 で終わる。
閾値・保留の決まりは無い。手で置いた値は出来事の板の道具の物と、次元 2 つ（64・1024）、語の多い行と少ない行の境（16 語以下／それより上。611 節と同じ群）。
既に決まっている分: 無い組でも首位は必ず立つ。無い組の点は雑音だけ。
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

import kotoyui_ask_event_board_run as E  # noqa: E402

VERSION = "無い役の点の診断 v1"
DIMS = (64, 1024)
FEW = 16
ONE, MANY, NONE = "在る1語", "在る2語以上", "無い"
KINDS = (ONE, MANY, NONE)


def jobs_of(outs, replies):
    """出来事の板の道具と同じ順の仕事の並び → [(範囲, 名, 出来事, つながり, 確かめ)]。"""
    jobs = []
    for o in outs:
        src, ev, links = o["記事"], {}, []
        for r, bs in sorted(o["行ごとの候補"].items(), key=lambda x: int(x[0])):
            ev.update(E.events_of((src, int(r)), bs))
            links += E.links_of((src, int(r)), bs)
        far = E.apart(ev, links)
        for r in sorted({k[0][1] for k in far}):
            jobs.append((E.ROWS, [src, r], {n: v for n, v in ev.items() if n[1] == r}, [k for k in links if k[0][1] == r], [(k, E.OTHER) for k in far if k[0][1] == r]))
        jobs.append((E.WHOLE, [src], ev, links, [(k, E.OTHER) for k in far]))
    for x in replies["文"]:
        src = tuple(x["名"])
        links = E.links_of(src, x["束"])
        jobs.append((E.REPLY, list(src), E.events_of(src, x["束"]), links, [(k, E.SAME) for k in links]))
    return jobs


def symbols_of(jobs):
    """出来事の板の道具と同じ番号（初めの読みと確かめの後の板を、仕事の順に並べて、初めて出た順）。"""
    return E.Symbols(*E.order_of(*[E.board(ev, links, E.proofs_at(given)[i]) for i in (0, 1) for _, _, ev, links, given in jobs]))


def top_two(pts):
    """→ (最高点, 次点との差 か None, 最高の候補の集まり)。"""
    order = sorted(pts.values(), reverse=True)
    return order[0], round(order[0] - order[1], 6) if len(order) > 1 else None, {c for c, v in pts.items() if v == order[0]}


def ask_all(tab, mem, wv):
    """全部の（名, 役）を聞く。→ ([組ごとの行], {在る組: 境目まで見た judge})。"""
    names, roles = list(dict.fromkeys(n for n, _ in tab)), list(dict.fromkeys(r for _, r in tab))
    cands = sorted({w for ws in tab.values() for w in ws})
    rows, kept = [], {}
    for n in names:
        for r in roles:
            pts = E.ask(mem, wv, n, r, cands, True)
            best, gap, who = top_two(pts)
            want = tab.get((n, r))
            rows.append(dict(名=list(n), 役=r, 分け=NONE if want is None else ONE if len(want) == 1 else MANY, 語の数=len(want or ()), 最高点=best, 次点との差=gap, 首位が答えの中=None if want is None else who <= want))
            if want is not None:
                kept[(n, r)] = E.judge(pts, want)
    return rows, kept


def spread(xs):
    return dict(数=len(xs), 最小=min(xs), 真ん中=E.mid(xs), 最大=max(xs)) if xs else dict(数=0)


def summary(rows):
    """組の並び → 分けごとの散らばりと、行をまたいだ重なり。"""
    out = {}
    for what in ("最高点", "次点との差"):
        by = {k: [x[what] for x in rows if x["分け"] == k and x[what] is not None] for k in KINDS}
        none = by[NONE]
        out[what] = dict(散らばり={k: spread(v) for k, v in by.items()}, 無い組のうち最小以上={k: sum(v >= min(by[k]) for v in none) if by[k] else None for k in (ONE, MANY)})
    here = [x["最高点"] for x in rows if x["分け"] != NONE]
    out["在る組の最高点"] = spread(here)
    out["在る組で首位が答えの外"] = sum(x["首位が答えの中"] is False for x in rows)
    return out


def pairs(rows):
    """同じ行の（無い組, 在る組）→ (無い組が在る組以上の数, 全部の数)。"""
    none, here = [x["最高点"] for x in rows if x["分け"] == NONE], [x["最高点"] for x in rows if x["分け"] != NONE]
    return sum(a >= b for a in none for b in here), len(none) * len(here)


def run(outs, replies, kept_out):
    jobs = jobs_of(outs, replies)
    sym = symbols_of(jobs)
    old = {tuple(s["名"]): {(w["次元"], w["ずらし"]): w["組"] for w in s["波"] if w["持ち方"] == E.MODES[0]} for s in kept_out["範囲ごと"] if s["範囲"] == E.ROWS}
    good, bad, cells = 0, [], []
    for dims in DIMS:
        for skip in E.SHIFTS:
            wv = sym.waves(dims, skip)
            for kind, name, ev, links, _ in jobs:
                if kind != E.ROWS:
                    continue
                tab = E.board(ev, links, frozenset())
                rows, kept = ask_all(tab, E.memory(tab, wv, True), wv)
                was = {(tuple(x[0]), x[1]): (x[3], x[4]) for x in old.get(tuple(name), {}).get((dims, skip), [])}
                miss = [k for k in set(was) | set(kept) if k not in was or k not in kept or was[k] != kept[k][:2]]
                good += len(set(was) | set(kept)) - len(miss)
                bad += [dict(行=name, 次元=dims, ずらし=skip, 名=list(k[0]), 役=k[1]) for k in miss]
                over, all_pairs = pairs(rows)
                cells.append(dict(行=name, 次元=dims, ずらし=skip, 語の数=sum(len(v) for v in ev.values()), 組=rows, 対で以上=over, 対の全部=all_pairs))
    res = dict(版=VERSION, 次元=list(DIMS), ずらし=list(E.SHIFTS), 記号の数=len(sym.ix), 確かめ=dict(合った数=good, 合わない数=len(bad), 合わない物=bad, 合う=not bad and good > 0))
    if not res["確かめ"]["合う"]:
        return res
    res["行ごと"] = cells
    res["数え"] = [dict(次元=d, ずらし=k, **count([c for c in cells if (c["次元"], c["ずらし"]) == (d, k)])) for d in DIMS for k in E.SHIFTS]
    return res


def count(cells):
    """1 つの次元・ずらしの、全部の行 → まとめ。"""
    few, many = [c for c in cells if c["語の数"] <= FEW], [c for c in cells if c["語の数"] > FEW]
    hit = lambda xs: [sum(c["対で以上"] > 0 for c in xs), len(xs)]  # noqa: E731
    return dict(対で以上=sum(c["対で以上"] for c in cells), 対の全部=sum(c["対の全部"] for c in cells), 例の在る行=hit(cells), 例の在る行_少ない=hit(few), 例の在る行_多い=hit(many), まとめ=summary([x for c in cells for x in c["組"]]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outs", nargs="+", required=True)
    ap.add_argument("--replies", required=True)
    ap.add_argument("--board", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    load = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    res = run([load(p) for p in a.outs], load(a.replies), load(a.board))
    res["材料の sha256"] = {os.path.basename(p): hashlib.sha256(open(p, "rb").read()).hexdigest() for p in a.outs + [a.replies, a.board]}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    o.write(("確かめ: 合った数 %d、合わない数 %d\n" % (res["確かめ"]["合った数"], res["確かめ"]["合わない数"])).encode("utf-8"))
    if not res["確かめ"]["合う"]:
        return 1
    for t in res["数え"]:
        o.write((json.dumps(t, ensure_ascii=False) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
