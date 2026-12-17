"""出来事に名を付けて仮につなぎ、確かめで読みを変え、取り消しで戻す形が、壊れずに動くかを見る診断（研究担当 #1516・#1518、測る側の claude、610 節、1 回）。

  python tools/kotoyui_ask_event_board_run.py --outs 出力1.json 出力2.json … --articles 記事1.json 記事2.json … --replies 返答.json --out 出力.json

入力:
  --outs      候補の範囲の診断（kotoyui_ask_relation_scope_run v1）の既存の出力。束はここから取る。
  --articles  同じ記事の文 {"記事":番号,"文":[…]}（--outs と同じ並び）。文字の範囲を取る行だけを解析し直す。
  --replies   {"文":[{"名":[…],"文":…,"束":[…]}, …]}。つなぎたい物の組。束は既存の出力の写し（解析し直した物と比べる）。
本体も恒久の記憶も変えない。乱数なし。正解の表は読まない。答えは作らない。宛先は道具が渡す（自力で決めない）。
板に残す物:
  出来事  名 =（記事番号か場面、行、述語の位置）。役・語（見出し語）・原文の行の中の文字の範囲（開始と終了。終了は含まない。順に当てて当たらない語は欠測）
  つながり 上の名・下の名・掛かり方。読みは 未確認／同じ出来事の一部／別の出来事
  確かめ  （出どころの名、つながり、読み）の集まり。同じ組は 1 つとして数える（再読では増えない）。違う出どころは別に残る
板は足し引きで更新せず、出来事・つながり・確かめの集まりから、毎回作り直す。
「同じ出来事の一部」と確かめたら、下の束の語を、上の名の下にも置く。役は 掛かり方（下の述語）、掛かり方 > 元の役（その子）。元の束は残す。1 段だけ。「別の出来事」は、つながりの読みの欄だけが変わる。
確かめの宛先: 混ぜたくない物 = 行の中の接続のうち、両方の束に主語（nsubj）が在り、主語の語の集まりが違う物の全部 → 別の出来事。つなぎたい物 = 返答の中の接続の全部 → 同じ出来事の一部。
持ち方:
  C表  （名, 役）→ 語の集まり。照らす側
  C波  名の波 ×（役の波 × 語の波 の和）。引く時は名と役の波を引く（共役を掛ける）
  B波  同じ束を、名を付けずに（役の波 × 語の波）で足す。引く時は役だけ
引き方: 引くのは C表に答えが在る（名, 役）だけ。候補は、足した範囲の見出し語（重ねなし）。答えが m 語なら、点の上から m 語の集まりが全部同じ時だけ「合う」。m 番目と次が同点なら「合わない」。
範囲: 行ごと（混ぜたくない物が在る行）、記事の全部、返答ごと。波 = i49zzzs_bind_state.waves（次元の番号の 3 乗）。記号の番号は、語・役・名の順に、初めて出た順（全部の段の板に出る物。段で変わらない）。
初めの確かめ: 解析し直した束が、既存の束と全部同じ。違えば「確かめ」だけを出して、終了コード 1 で終わる。
手で置いた値: 次元 64・128・256・1024、番号のずらし 5 通り、同点 = 小数 6 桁で同じ、主語 = nsubj だけ、出どころの名 2 つ、つなぐのは 1 段。しきい値は無い。
未測定: 無い役を聞かれて「無い」と分かるか、宛先の自力の判断、経験の学習。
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

VERSION = "出来事の板の診断 v1"
DIMS = (64, 128, 256, 1024)
SHIFTS = (0, 1000, 2000, 3000, 4000)
SUBJ = "nsubj"
YET, SAME, OTHER = "未確認", "同じ出来事の一部", "別の出来事"
SOURCES = ("確かめ 1", "確かめ 2")
STAGES = ("①初めの読み", "②確かめ", "③同じ根拠の再読", "④別の出どころの確かめ", "⑤取り消し")
MODES = ("C波", "B波")
ROWS, WHOLE, REPLY = "行ごと", "記事の全部", "返答ごと"


# ---- 板 ----
def spans(text, toks):
    """語の並び → {語の番号: (開始, 終了) か None}。行の頭から順に当てる。間に空白以外が挟まる時は欠測。"""
    out, cur = {}, 0
    for t in toks:
        at = text.find(t[5], cur)
        if not t[5] or at < 0 or text[cur:at].strip():
            out[t[0]] = None
            continue
        out[t[0]], cur = (at, at + len(t[5])), at + len(t[5])
    return out


def events_of(src, bundles):
    """束の並び → {名: [(役, 見出し語, 語の番号)]}。"""
    return {src + (b["述語の位置"],): [(w["役"], w["原形"], w["位置"]) for w in b["語"]] for b in bundles}


def links_of(src, bundles):
    """下向きの接続だけ（両端が同じ束の並びに在る物）→ [(上の名, 下の名, 掛かり方)]。"""
    at = {b["述語の位置"] for b in bundles}
    return [(src + (b["述語の位置"],), src + (c["位置"],), c["掛かり方"]) for b in bundles for c in b["接続"] if c["向き"] == "下" and c["位置"] in at]


def subjects(ev, name):
    return {w for r, w, _ in ev[name] if r == SUBJ}


def apart(ev, links):
    """両方に主語が在り、主語の語が違うつながり。"""
    return [k for k in links if subjects(ev, k[0]) and subjects(ev, k[1]) and subjects(ev, k[0]) != subjects(ev, k[1])]


def reading(link, proofs):
    got = {p[2] for p in proofs if p[1] == link}
    assert len(got) <= 1, "食い違う確かめは、この診断では扱わない"
    return got.pop() if got else YET


def board(ev, links, proofs):
    """→ {（名, 役）: 語の集まり}。材料の集まりから毎回作る。"""
    tab = {}
    for name, ws in ev.items():
        for role, w, _ in ws:
            tab.setdefault((name, role), set()).add(w)
    for up, low, label in links:
        if reading((up, low, label), proofs) == SAME:
            for role, w, _ in ev[low]:
                tab.setdefault((up, label if role == P.SELF else label + ">" + role), set()).add(w)
    return tab


def proofs_at(given):
    """段ごとに受けた確かめ（受けた順の並び）→ 段ごとの集まり。given = [(つながり, 読み)]。"""
    one = [(SOURCES[0], k, r) for k, r in given]
    two = [(SOURCES[1], k, r) for k, r in given]
    heard = [[], one, one + one, one + one + two, [p for p in one + one + two if p[0] not in SOURCES]]
    return [frozenset(h) for h in heard]


# ---- 波 ----
class Symbols:
    """語・役・名に番号を付ける。kinds = [(語の並び), (役の並び), (名の並び)]。"""

    def __init__(self, words, roles, names):
        self.ix = {}
        for kind, xs in (("語", words), ("役", roles), ("名", names)):
            for x in xs:
                self.ix.setdefault((kind, x), len(self.ix))
        self.kept = {}

    def waves(self, dims, skip):
        import i49zzzs_bind_state as BS
        if (dims, skip) not in self.kept:
            self.kept[(dims, skip)] = BS.waves(len(self.ix), dims, skip=skip)
        w = self.kept[(dims, skip)]
        return lambda kind, x: w[self.ix[(kind, x)]]


def memory(tab, wv, named):
    import numpy as np
    terms = [wv("役", r) * wv("語", w) * (wv("名", n) if named else 1) for (n, r), ws in tab.items() for w in sorted(ws)]
    return np.sum(terms, axis=0)


def ask(mem, wv, name, role, cands, named):
    """→ {候補: 点}（正しい語の点の見込みは 1）。"""
    import numpy as np
    key = wv("役", role) * (wv("名", name) if named else 1)
    x = mem * np.conj(key)
    near = np.real(np.conj(np.stack([wv("語", c) for c in cands])) @ x) / len(x)
    return {c: round(float(v), 6) for c, v in zip(cands, near)}


def judge(pts, want):
    """→ (合うか, m 番目と次の点の差, 1 位が答えの中か, 1 位の同点の数)。"""
    order = sorted(pts.values(), reverse=True)
    m, top = len(want), {c for c, v in pts.items() if v == order[0]}
    gap = order[m - 1] - order[m] if len(order) > m else None
    ok = {c for c, v in pts.items() if v >= order[m - 1]} == want
    return ok, None if gap is None else round(gap, 6), top <= want, len(top)


def crossed(pts, mine, theirs):
    """相手側だけの主語が、元の主語と並ぶか上に来たか。どちらかだけの語が無ければ None。"""
    a, b = mine - theirs, theirs - mine
    return None if not a or not b else max(pts[w] for w in b) >= min(pts[w] for w in a)


# ---- 流し ----
def order_of(*tabs):
    """板の並び → 語・役・名の、初めて出た順。"""
    words, roles, names = {}, {}, {}
    for tab in tabs:
        for (n, r), ws in tab.items():
            names[n] = roles[r] = None
            for w in sorted(ws):
                words[w] = None
    return list(words), list(roles), list(names)


def scope_run(ev, links, given, sym):
    """1 つの範囲を、段・次元・ずらし・持ち方ごとに引く。"""
    ps = proofs_at(given)
    tabs = [board(ev, links, p) for p in ps]
    cands = sorted({w for t in tabs[0].values() for w in t})
    sub = [k for k, r in given if r == OTHER]
    out = dict(語の数=sum(len(v) for v in ev.values()), 候補の数=len(cands), 引く組=len(tabs[0]), 二語以上の組=sum(len(v) > 1 for v in tabs[0].values()), 波=[],
               段=[dict(段=STAGES[i], 確かめの数=len(p), 根拠の数=len({(q[0], q[1]) for q in p}), つながり=[dict(上=k[0], 下=k[1], 掛かり方=k[2], 読み=reading(k, p), 出どころ=sorted(q[0] for q in p if q[1] == k)) for k in links],
                        板が初めと同じ=tabs[i] == tabs[0], 板が前の段と同じ=i > 0 and tabs[i] == tabs[i - 1], 増えた組=[[list(n), r, sorted(tabs[i][(n, r)])] for n, r in tabs[i] if (n, r) not in tabs[0]],
                        初めの組の答えが同じ=all(tabs[i][k] == v for k, v in tabs[0].items())) for i, p in enumerate(ps)])
    for dims in DIMS:
        for skip in SHIFTS:
            wv = sym.waves(dims, skip)
            for mode in MODES:
                named, by, full = mode == MODES[0], [], []
                for tab in tabs:
                    mem = memory(tab, wv, named)
                    pts = {k: ask(mem, wv, k[0], k[1], cands, named) for k in tab}
                    full.append(pts)
                    by.append({k: judge(pts[k], tab[k]) for k in tab})
                rec = dict(次元=dims, ずらし=skip, 持ち方=mode, 引く組=len(by[0]), 合う=sum(v[0] for v in by[0].values()), 合う一語=sum(v[0] for k, v in by[0].items() if len(tabs[0][k]) == 1), 合う二語以上=sum(v[0] for k, v in by[0].items() if len(tabs[0][k]) > 1),
                           組=[[list(k[0]), k[1], len(tabs[0][k])] + list(v) for k, v in by[0].items()],
                           段の点が同じ={"③と②": full[2] == full[1], "④と②": full[3] == full[1], "⑤と①": full[4] == full[0]}, 段ごとの合う数=[[sum(v[0] for v in b.values()), len(b)] for b in by],
                           増えた組=[[list(k[0]), k[1], len(tabs[1][k])] + list(v) for k, v in by[1].items() if k not in tabs[0]],
                           初めの組で合い方が変わった数=[sum(b[k][0] != by[0][k][0] for k in by[0]) for b in by],
                           相手の主語=[dict(上=k[0], 下=k[1], 並ぶか上=crossed(full[0][(k[0], SUBJ)], subjects(ev, k[0]), subjects(ev, k[1]))) for k in sub])
                out["波"].append(rec)
    return out


def same(a, b):
    return json.dumps(a, ensure_ascii=False, sort_keys=True) == json.dumps(b, ensure_ascii=False, sort_keys=True)


def span_table(bundles, at):
    return [[b["述語の位置"], w["役"], w["原形"], at[w["位置"]]] for b in bundles for w in b["語"]]


def mid(xs):
    return sorted(xs)[len(xs) // 2]


def run(parse, outs, articles, replies):
    arts, checks, span = [], [], []
    for o, a in zip(outs, articles):
        assert o["記事"] == a["記事"], "出力と記事の並びが違う"
        src = o["記事"]
        ev, links = {}, []
        for r, bs in sorted(o["行ごとの候補"].items(), key=lambda x: int(x[0])):
            ev.update(events_of((src, int(r)), bs))
            links += links_of((src, int(r)), bs)
        arts.append((src, ev, links, apart(ev, links)))
        for r in sorted({k[0][1] for k in arts[-1][3]}):
            text = a["文"][r - 1]
            toks = parse(text)
            checks.append(dict(名=[src, r], 同じ=same(P.bundles(toks), o["行ごとの候補"][str(r)])))
            span.append(dict(名=[src, r], 範囲=span_table(o["行ごとの候補"][str(r)], spans(text, toks)) if checks[-1]["同じ"] else None))
    reps = []
    for x in replies["文"]:
        src, toks = tuple(x["名"]), parse(x["文"])
        bs = P.bundles(toks)
        checks.append(dict(名=list(src), 同じ=same(bs, x["束"])))
        span.append(dict(名=list(src), 範囲=span_table(bs, spans(x["文"], toks))))
        reps.append((src, events_of(src, bs), links_of(src, bs)))
    res = dict(版=VERSION, 次元=list(DIMS), ずらし=list(SHIFTS), 持ち方=list(MODES), 段=list(STAGES), 確かめ=checks, 確かめが全部同じ=all(c["同じ"] for c in checks))
    if not res["確かめが全部同じ"]:
        return res
    jobs = []
    for src, ev, links, far in arts:
        for r in sorted({k[0][1] for k in far}):
            one = {n: v for n, v in ev.items() if n[1] == r}
            jobs.append((ROWS, [src, r], one, [k for k in links if k[0][1] == r], [(k, OTHER) for k in far if k[0][1] == r]))
        jobs.append((WHOLE, [src], ev, links, [(k, OTHER) for k in far]))
    jobs += [(REPLY, list(src), ev, links, [(k, SAME) for k in links]) for src, ev, links in reps]
    tabs = [board(ev, links, p) for i in (0, 1) for _, _, ev, links, given in jobs for p in [proofs_at(given)[i]]]
    sym = Symbols(*order_of(*tabs))
    res["範囲ごと"] = [dict(範囲=kind, 名=name, **scope_run(ev, links, given, sym)) for kind, name, ev, links, given in jobs]
    got = [s[3] for row in span for s in row["範囲"]]
    res["文字の範囲"] = dict(語の数=len(got), 欠測=sum(g is None for g in got), 行ごと=span)
    res["記号の数"] = len(sym.ix)
    res["混ぜたくない物の数"] = {str(a[0]): len(a[3]) for a in arts}
    res["数え"] = total(res["範囲ごと"])
    return res


def total(scopes):
    """範囲・持ち方・次元ごとに、ずらし 5 通りの合う数と真ん中の値。"""
    out = []
    for kind in (ROWS, WHOLE, REPLY):
        xs = [s for s in scopes if s["範囲"] == kind]
        for mode in MODES:
            for dims in DIMS:
                recs = [[w for s in xs for w in s["波"] if (w["持ち方"], w["次元"], w["ずらし"]) == (mode, dims, k)] for k in SHIFTS]
                hits = [sum(w["合う"] for w in r) for r in recs]
                over = [sum(bool(c["並ぶか上"]) for w in r for c in w["相手の主語"]) for r in recs]
                out.append(dict(範囲=kind, 持ち方=mode, 次元=dims, 引く組=sum(w["引く組"] for w in recs[0]), 合う=hits, 合う真ん中=mid(hits),
                                相手の主語の数=sum(c["並ぶか上"] is not None for w in recs[0] for c in w["相手の主語"]), 並ぶか上=over, 並ぶか上真ん中=mid(over), 段の点が同じ=all(v for r in recs for w in r for v in w["段の点が同じ"].values())))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outs", nargs="+", required=True)
    ap.add_argument("--articles", nargs="+", required=True)
    ap.add_argument("--replies", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert len(a.outs) == len(a.articles), "出力と記事の数が違う"
    import kotoyui_parser as KP
    load = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    res = run(KP.make(), [load(p) for p in a.outs], [load(p) for p in a.articles], load(a.replies))
    res["材料の sha256"] = {os.path.basename(p): hashlib.sha256(open(p, "rb").read()).hexdigest() for p in a.outs + a.articles + [a.replies]}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    o.write(("解析し直した束: %d のうち %d が同じ\n" % (len(res["確かめ"]), sum(c["同じ"] for c in res["確かめ"]))).encode("utf-8"))
    if not res["確かめが全部同じ"]:
        return 1
    o.write((json.dumps(dict(記号の数=res["記号の数"], 混ぜたくない物=res["混ぜたくない物の数"], 語=res["文字の範囲"]["語の数"], 欠測=res["文字の範囲"]["欠測"]), ensure_ascii=False) + "\n").encode("utf-8"))
    for t in res["数え"]:
        o.write((json.dumps(t, ensure_ascii=False) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
