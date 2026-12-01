"""I49zzzy 段 2: 状態を、語の順と掛かり方まで入れて読む（研究担当の案 = 掲示板 #78。未確定の試し）。

run144 で、語の見出しを数えるだけでは、文字より良く成らなかった。「終えた」と「終えていない」、「A をやめて B に入った」と「B をやめて A に戻った」は、語を数えるだけでは同じに見える。
ここでは、GiNZA の解析（見出し語・品詞・掛かる先）から、語の順と掛かり方を残した表し方を作る。状態の語の表は手で作らない。品詞と掛かり方で分けるだけ。
行 = dict(題材, 対象, 文, 状態, 語)。語 = [(見出し語, UPOS, 掛かる先の番号（1 始まり、0 は根）, 掛かり方, 表の形)]（記号は除くが、番号は元のまま持つ）。
読み方（READS）:
  文字の数え                     文字 2 つ組（比べ役。run142・run144 と同じ物）
  見出し語・全部の語             run144 と同じ物（比べ役）
  隣り合う 2 語                  見出し語の、隣どうしの組（順つき）
  述語と後ろに付く語             述語（動詞・形容詞）ごとに、すぐ後ろに続く助動詞・接続助詞・助詞の並びを取る。「述語 + 並び」と「並びだけ」の 2 つを数える（並びだけ = 述語が違っても同じ言い方を結ぶ）
  述語と後ろに付く語・順を落とす   上と同じ語を、順を捨てて数える（語の順の比べ役）
  掛かり方の組                   （掛かる先の見出し語, 掛かり方, 掛かる語の見出し語）
  全部の語 + 述語と後ろに付く語   2 つの近さの平均
  対象に掛かる述語               対象の語を文の中で探し、そこから掛かる先を辿って最初に着く述語と、その後ろに付く語だけを数える（対象を指定する診断用。対象が見つからない文は「述語と後ろに付く語」に戻す）
当て方は、一番近い学びの例の状態を返す形だけ（研究担当の指定）。同点は、学びの並びで先の物。「何も無い」も学びに有るので選べる。
確かめの世界: 学びの状態の印を、黄金比の歩みで並べ替える。
乱数は使わない。手で置いた物: 述語と見る品詞、後ろに付く語と見る品詞、近さ = cos、平均の重み（等しい）。
"""
from __future__ import annotations

from collections import Counter

import i49zzzk_text_scene as K
import i49zzzv_word_gate as G
import i49zzzy_state_words as Y

READS = ("文字の数え", "見出し語・全部の語", "隣り合う 2 語", "述語と後ろに付く語", "述語と後ろに付く語・順を落とす", "掛かり方の組", "全部の語 + 述語と後ろに付く語", "対象に掛かる述語")
PRED = ("VERB", "ADJ")
TAIL = ("AUX", "SCONJ", "PART")
SKIP = ("PUNCT", "SYM", "SPACE")


def read_conllu(path):
    """conllu → {sent_id: [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)]}（記号は除く。番号は元のまま）。"""
    out, sid, toks = {}, None, []
    with open(path, encoding="utf-8") as f:
        for raw in list(f) + [""]:
            ln = raw.rstrip("\n")
            if ln.startswith("# sent_id = "):
                sid, toks = ln[len("# sent_id = "):].strip(), []
            elif ln and not ln.startswith("#"):
                c = ln.split("\t")
                if len(c) >= 8 and c[0].isdigit() and c[3] not in SKIP:
                    toks.append((int(c[0]), c[2], c[3], int(c[6]) if c[6].isdigit() else 0, c[7], c[1]))
            elif not ln and sid is not None:
                out[sid] = toks
                sid = None
    return out


def chains(toks, only=None):
    """述語ごとに (述語の見出し語, 後ろに続く語の見出し語の並び)。only = 述語の番号の集まり（指定した述語だけ）。"""
    out = []
    for k, t in enumerate(toks):
        if t[2] not in PRED or (only is not None and t[0] not in only):
            continue
        tail = []
        for u in toks[k + 1:]:
            if u[2] not in TAIL:
                break
            tail.append(u[1])
        out.append((t[1], tuple(tail)))
    return out


def chain_feats(cs, ordered=True):
    f = Counter()
    for verb, tail in cs:
        tl = tail if ordered else tuple(sorted(tail))
        f[("述", verb) + tl] += 1
        f[("付",) + tl] += 1
    return f


def target_preds(toks, target):
    """対象の語（表の形か見出し語が、対象の文字の並びに含まれる名詞）から、掛かる先を辿って最初に着く述語の番号。"""
    by = {t[0]: t for t in toks}
    out = set()
    for t in toks:
        if t[2] in ("NOUN", "PROPN") and target and (t[5] in target or t[1] in target or target in t[5]):
            cur, seen = t, set()
            while cur is not None and cur[0] not in seen:
                seen.add(cur[0])
                if cur[2] in PRED:
                    out.add(cur[0])
                    break
                cur = by.get(cur[3])
    return out


def rep(row, read):
    toks = row["語"]
    if read == "文字の数え":
        return Counter(K.grams(row["文"]))
    if read == "見出し語・全部の語":
        return Counter(t[1] for t in toks)
    if read == "隣り合う 2 語":
        return Counter((a[1], b[1]) for a, b in zip(toks, toks[1:]))
    if read == "述語と後ろに付く語":
        return chain_feats(chains(toks))
    if read == "述語と後ろに付く語・順を落とす":
        return chain_feats(chains(toks), ordered=False)
    if read == "掛かり方の組":
        by = {t[0]: t for t in toks}
        return Counter((by[t[3]][1], t[4], t[1]) for t in toks if t[3] in by)
    if read == "全部の語 + 述語と後ろに付く語":
        return (Counter(t[1] for t in toks), chain_feats(chains(toks)))
    ps = target_preds(toks, row.get("対象") or "")
    return chain_feats(chains(toks, ps)) if ps else chain_feats(chains(toks))


def cos(a, b):
    if isinstance(a, tuple):
        return sum(Y.cos(x, y) for x, y in zip(a, b)) / len(a)
    return Y.cos(a, b)


def nearest(R, ys, x):
    """→ (読んだ状態, 一番の近さ, 同点で別の状態も一番だったか)。"""
    sims = [cos(x, r) for r in R]
    j = max(range(len(sims)), key=lambda k: (sims[k], -k))
    tie = sims[j] == 0 or any(s == sims[j] and y != ys[j] for s, y in zip(sims, ys))
    return ys[j], float(sims[j]), tie


def unseen_rate(train, evals):
    """評価の文の語（見出し語）の内、学びに 1 度も出ない物の割合。"""
    known = {t[1] for r in train for t in r["語"]}
    ws = [t[1] for r in evals for t in r["語"]]
    return round(sum(w not in known for w in ws) / len(ws), 4) if ws else None


def measure(train, evals, reads=READS, hold_topic=True):
    """→ dict(まとめ=[読み方ごとに 当たり・状態ごとの当たり・同点の行・確かめの世界の当たり・読み違いの行き先], 行ごと=[正解・読み方ごとの読みと近さ], 学びに無い語の割合)。文も語も出さない。
    hold_topic = 評価の文と同じ題材の例を、学びから抜く。"""
    perm = G.golden_perm(len(train)) if len(train) > 1 else [0]
    null_y = [train[int(perm[i])]["状態"] for i in range(len(train))]
    states = sorted({r["状態"] for r in evals})
    rows = [dict(正解=r["状態"], 語の数=len(r["語"]), 読み={}, 近さ={}) for r in evals]
    summary = []
    for read in reads:
        TR = [rep(r, read) for r in train]
        got, ties, nulls = [], 0, []
        for r, rec in zip(evals, rows):
            keep = [i for i, x in enumerate(train) if not hold_topic or x["題材"] != r["題材"]]
            x = rep(r, read)
            g, s, tie = nearest([TR[i] for i in keep], [train[i]["状態"] for i in keep], x)
            got.append(g)
            ties += tie
            nulls.append(nearest([TR[i] for i in keep], [null_y[i] for i in keep], x)[0])
            rec["読み"][read], rec["近さ"][read] = g, round(s, 3)
        miss = Counter(f"{r['状態']} → {g}" for g, r in zip(got, evals) if g != r["状態"])
        summary.append({"読み方": read, "行": len(evals), "当たり": sum(g == r["状態"] for g, r in zip(got, evals)),
                        "状態ごとの当たり": {s: f"{sum(g == s for g, r in zip(got, evals) if r['状態'] == s)} / {sum(r['状態'] == s for r in evals)}" for s in states},
                        "同点の行": ties, "確かめの世界の当たり": sum(g == r["状態"] for g, r in zip(nulls, evals)), "読み違いの行き先": dict(sorted(miss.items()))})
    return dict(まとめ=summary, 行ごと=rows, 学びに無い語の割合=unseen_rate(train, evals))


def measure_pairs(train, pairs, reads=READS):
    """対象を指定する診断。pairs = [(対の番号, 行 a, 行 b)]。入力は「対象 + 文」。→ 読み方ごとに dict(対, 両方当たり, 片方だけ, 両方外れ, 同じ状態と読んだ対, 同点の対, 対象が見つからない文)。"""
    out = []
    for read in reads:
        TR, ys = [rep(r, read) for r in train], [r["状態"] for r in train]
        both = one = none = same = tie = lost = 0
        for _, a, b in pairs:
            ga, _, ta = nearest(TR, ys, rep(a, read))
            gb, _, tb = nearest(TR, ys, rep(b, read))
            ok = (ga == a["状態"]) + (gb == b["状態"])
            both, one, none = both + (ok == 2), one + (ok == 1), none + (ok == 0)
            same += ga == gb
            tie += ta or tb
            lost += sum(not target_preds(r["語"], r.get("対象") or "") for r in (a, b))
        out.append({"読み方": read, "対": len(pairs), "両方当たり": both, "片方だけ": one, "両方外れ": none, "同じ状態と読んだ対": same, "同点の対": tie, "対象が見つからない文": lost})
    return out
