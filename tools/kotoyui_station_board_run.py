"""200 行を保存した語板の横で 1 回読み、行ごとの揺れが困難の行と重なるかを見る（研究担当 #1162、451 節の候補（1）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_station_board_run.py --lines 行.json --check 採点.json --mask 伏せの表.json --result 450節の出力.json \
      --conllu 文.conllu --content 内容語の板.json --func 機能語の板.json --board board.pkl --out 出力.json [--train 50000 --D 8192]

語板は学ばない・書き換えない（433 節と同じ読み込み。読む前と後でファイルの sha256 を照らす）。所在の表にも判定にも混ぜない。
行は GiNZA（spacy の ja_ginza）で 1 行を 1 文として解析し、語板の学びと同じ形（内容語と詰め物、節ごとの印）にする。
行ごとの値（どれも既存の口の値。新しい点は作らない）:
  walk（元の詰め物を前の文脈に置く、練習の時の形）の間ごとの 今 と 三つ（R1+R2+R3）の首位。
  比べられる間 = 今 と 三つ の首位がどちらも 1 つに決まる間（首位が同点なら比べられない、同点として別に数える）。
  揺れ = 首位不一致の間の数 ／ 比べられる間の数。補助: 元の詰め物の 今 の順位（候補の外なら別に数える）。
  別記: 間の無い行（内容語が無い）、未知語（内容語の板に無い原形）の数、間の数（長さ）。
困難の行 = 採点の対象の行のうち、450 節の既定の読み方で表に入らなかった行と誤登録の行（450 節の出力から取る）。
主の比べ: 対象の行のうち揺れが測れた行を揺れの大きい順に並べ、上位 6 行に困難の行がいくつ入るか。境界の同点は、入り得る数の幅で出す。
  偶然の見込み = 6 × 困難で測れた行 ／ 測れた行。物A の語の在る行と、対象の外で語の在る行（比喩）は別に出す。
出力と標準出力は行番号と数だけ（文・語は出さない）。手で置いた値: 上位 6（#1162 の指定）、1 行 = 1 文、首位の同点は比べない。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for d in (os.path.join(HERE, "..", "intervention", "past"), os.path.join(HERE, "..", "intervention"), HERE):
    sys.path.insert(0, d)
import kotoyui_station_tally_run as TL  # noqa: E402

VERSION = "200 行と保存した語板の揺れ v0.1"
TOP = 6


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def ginza_sents(lines):
    import spacy
    nlp = spacy.load("ja_ginza")
    out = []
    for i, s in enumerate(lines, 1):
        doc = nlp(s)
        toks = [dict(form=t.orth_, lemma=t.lemma_, upos=t.pos_, xpos=t.tag_, dep=t.dep_) for t in doc]
        out.append(dict(id=str(i), text="", toks=toks))
    return out


def top1(v):
    mx = v.max()
    w = np.flatnonzero(v == mx)
    return int(w[0]) if len(w) == 1 else None


def line_wobble(m, S, s):
    import i48ab_long_grain as G
    import i48ae_marks as AE
    cont, gaps, _ = G.split(s)
    row = dict(間=len(cont), 未知語=sum(1 for l, _, _ in cont if l not in S.cb))
    if not cont:
        return dict(row, 比べられる間=0, 首位不一致=0, 同点=0, 揺れ=None, 元の順位=[], 候補の外=0)
    keys = [(l, u) for l, _, u in cont]
    xs = AE.items(S, s, "節")
    out, _ = m.walk(keys, xs, gold=[x["y"] for x in xs])
    comp = mis = tie = outside = 0
    ranks = []
    for x, o in zip(xs, out):
        a, b = top1(o["今"]), top1(o["三つ"])
        if a is None or b is None:
            tie += 1
        else:
            comp += 1
            mis += a != b
        y = m.cid(x["y"])
        if y == m.nc - 1:
            outside += 1
        else:
            ranks.append(int((o["今"] > o["今"][y]).sum()) + 1)
    return dict(row, 比べられる間=comp, 首位不一致=mis, 同点=tie, 揺れ=round(mis / comp, 4) if comp else None, 元の順位=ranks, 候補の外=outside)


def hard_lines(result, targets):
    y = result["読み方"]["既定"]
    by = {x["行"]: x for x in y["行"]}
    missing = sorted(t for t in targets if by[t]["表"]["結果"] != "記録")
    bad = sorted(b["行"] for b in y["誤登録の行"])
    return missing, bad


def top_overlap(rows, hard, top=TOP):
    """揺れの大きい順の上位 top 行に困難の行がいくつ入るか。境界の同点は (少ない方, 多い方) の幅で返す。"""
    ok = sorted(((r["揺れ"], n) for n, r in rows.items() if r["揺れ"] is not None), key=lambda t: -t[0])
    if not ok:
        return dict(測れた行=0)
    k = min(top, len(ok))
    cut = ok[k - 1][0]
    above = [n for v, n in ok if v > cut]
    edge = [n for v, n in ok if v == cut]
    need = k - len(above)
    h_above = sum(n in hard for n in above)
    h_edge = sum(n in hard for n in edge)
    lo = h_above + max(0, need - (len(edge) - h_edge))
    hi = h_above + min(need, h_edge)
    n_hard = sum(n in hard for _, n in ok)
    return dict(測れた行=len(ok), 困難で測れた行=n_hard, 上位=k, 上位の困難=[lo, hi], 偶然の見込み=round(k * n_hard / len(ok), 3),
                境界の揺れ=cut, 境界の同点の行=len(edge), 上位の行=[n for _, n in ok[:k]])


def summarize(rows, ids):
    rs = [rows[n] for n in ids if n in rows]
    w = [r["揺れ"] for r in rs if r["揺れ"] is not None]
    return dict(行=len(rs), 測れた行=len(w), 揺れの平均=round(float(np.mean(w)), 4) if w else None,
                間なし=sum(r["間"] == 0 for r in rs), 未知語のある行=sum(r["未知語"] > 0 for r in rs))


def observe(m, S, sents, lines, check, mask, result):
    targets = {t["行"] for t in check["対象"]}
    missing, bad = hard_lines(result, targets)
    hard = set(missing) | set(bad)
    rows = {i: line_wobble(m, S, s) for i, s in enumerate(sents, 1)}
    has = TL.word_lines(lines, mask, check.get("物", "物A"))
    tg = {n: rows[n] for n in targets}
    res = dict(困難の行=dict(表に入らない=missing, 誤登録=bad), 主の比べ=top_overlap(tg, hard),
               群={"困難": summarize(rows, sorted(hard)), "対象の残り": summarize(rows, sorted(targets - hard)),
                  "物Aの語の在る対象の行": summarize(rows, sorted(has & targets)), "対象の外": summarize(rows, sorted(set(rows) - targets))},
               語の在る対象の外の行={n: rows[n] for n in sorted(has - targets)},
               全行=dict(行=len(rows), 間なし=sum(r["間"] == 0 for r in rows.values()), 首位の同点の間=sum(r["同点"] for r in rows.values()),
                        長さと揺れ=[[r["間"], r["揺れ"]] for r in rows.values() if r["揺れ"] is not None]),
               行=rows)
    return res


def load_board(a):
    import i48ab_long_grain as G
    import i48ad_lookahead as AD
    import kotoyui_board_state as ST
    sents = G.read_conllu(a.conllu)
    tr = [s for s in sents if zlib.crc32(s["id"].encode()) % 20 != 0][:-2000][: a.train]
    with open(a.content, encoding="utf-8") as f:
        cb = json.load(f)
    with open(a.func, encoding="utf-8") as f:
        func = G.Func(json.load(f))
    S = G.AttrSpace(cb, func, a.D, bands=("B", "C", "D", "E", "G"))
    fill = AD.Fill(S)
    for s in tr:
        fill.see(s)
    m = ST.load(a.board, S, fill, check=True)
    m.refresh()
    return m, S, len(tr)


def main():
    ap = argparse.ArgumentParser()
    for k in ("lines", "check", "mask", "result", "conllu", "content", "func", "board", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--train", type=int, default=50000)
    ap.add_argument("--D", type=int, default=8192)
    a = ap.parse_args()
    load = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    lines, check, mask, result = load(a.lines), load(a.check), load(a.mask), load(a.result)
    t = {}
    h0 = sha(a.board)
    t0 = time.time()
    m, S, n_tr = load_board(a)
    t["読み込み"] = round(time.time() - t0, 1)
    t1 = time.time()
    sents = ginza_sents(lines)
    t["解析"] = round(time.time() - t1, 1)
    t2 = time.time()
    res = observe(m, S, sents, lines, check, mask, result)
    t["観測"] = round(time.time() - t2, 1)
    res.update(版=VERSION, 学びの文=n_tr, 時間=t, 型=type(m).__name__, 語板のsha256の前後=[h0[:12], sha(a.board)[:12]])
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, sha(a.out)[:12])).encode("utf-8"))
    for k in ("型", "学びの文", "時間", "語板のsha256の前後", "困難の行", "主の比べ", "群", "語の在る対象の外の行"):
        w({k: res[k]})
    w(dict(全行={k: v for k, v in res["全行"].items() if k != "長さと揺れ"}))
    for n, r in res["行"].items():
        w(dict(行=n, **r))


if __name__ == "__main__":
    main()
