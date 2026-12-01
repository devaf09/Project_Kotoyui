"""I49zzzu 段 2: 状況波を、本物の行で見るための部品。場面 = 章。場面の鍵を「直前の数行」から作った時に、どこまで働くか。

研究担当の組み方（掲示板 #52）に沿う。先に、こちらの突っ込みの確かめ（同じ章の数行どうしは、別の章の数行より似るか）を数える。
ここに有る物:
  windows(rows, c)          行ごとの「直前の c 行」（同じ章の中だけ。章の頭で c 行に足りない行は外す）。
  context_keys(rows, c, dims)   その数行の、文字 2 つ組の波の和の位相（場面の鍵の候補）。
  context_sim(rows, c, dims, n)   黄金比の歩みで選んだ行について、鍵どうしの近さを 3 つに分けて数える:
                                  同じ章の離れた所 / 同じ本の別の章 / 別の本。同じ章と別の章を分けられる割合（半々 = .5）。数えの cos（珍しさの重み付き）でも同じ物を数える。
  chapter_guess(rows, c, dims, n) 直前の c 行だけから、どの章かを当てる（章の節からその数行の分を引いてから比べる。当てずっぽうは 1 ÷ 章の数）。
  bound_search(rows, queries, c, dims)   行の鍵 × その行の場面の鍵（直前の c 行から）を葉に持ち、問いの鍵 × 渡した場面の鍵で引く。渡す場面の鍵を変える:
                                  同じ行の鍵（書いた時の鍵をそのまま渡す。思い出せたかは測れない。上の限り）/ 同じ章の離れた所の鍵 / 別の章の鍵 / 問いの文から作った鍵。
                                  比べ役: 場面無しの平らな検索、正解の章を渡して章の中だけを引く形（上の限り）。
乱数は使わない。手で置いた物: 直前の行の数 c、「離れた所」= 2c 行より離れた行、次元、選ぶ行の数。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzs_bind_state as M
import i49zzzt_books as B
import i49zzzt_tree as T

PHI = M.PHI


def windows(rows, c):
    """→ {行の位置: 直前の c 行の位置の並び}（同じ本・同じ章の中で c 行そろう行だけ）。"""
    out = {}
    for i in range(len(rows)):
        if i >= c and all(rows[j][0] == rows[i][0] and rows[j][1] == rows[i][1] for j in range(i - c, i)):
            out[i] = list(range(i - c, i))
    return out


def context_keys(rows, c, dims):
    """→ (行の位置の並び, 鍵の行列, 文字 2 つ組の数えの並び)。"""
    win = windows(rows, c)
    sums = np.asarray([T.gram_sum(r[3], dims) for r in rows], dtype=np.complex64)
    cnt = [B.grams(r[3]) for r in rows]
    ids = sorted(win)
    keys = np.asarray([np.exp(1j * np.angle(sums[win[i]].sum(0))) for i in ids], dtype=np.complex64)
    counts = [sum((cnt[j] for j in win[i]), Counter()) for i in ids]
    return ids, keys, counts


def _golden(n, k):
    out, i = [], 1
    while len(out) < min(k, n):
        j = int((i * PHI * n) % n)
        i += 1
        if j not in out:
            out.append(j)
    return out


def _auc(a, b):
    """a の値が b の値より上に来る割合（同点は半分）。並べ替えて数える（組の数が多くても、表を作らない）。"""
    a, b = np.sort(np.asarray(a, dtype=np.float64)), np.sort(np.asarray(b, dtype=np.float64))
    below = np.searchsorted(b, a, side="left")
    ties = np.searchsorted(b, a, side="right") - below
    return float((below.sum() + 0.5 * ties.sum()) / (len(a) * len(b)))


def _idf(rows):
    df = Counter(k for r in rows for k in B.grams(r[3]))
    n = len(rows)
    return {k: float(np.log(n / v)) for k, v in df.items()}


def _wcos(a, b, idf):
    num = sum(v * b.get(k, 0) * idf.get(k, 0.0) ** 2 for k, v in a.items())
    na = np.sqrt(sum((v * idf.get(k, 0.0)) ** 2 for k, v in a.items())) or 1.0
    nb = np.sqrt(sum((v * idf.get(k, 0.0)) ** 2 for k, v in b.items())) or 1.0
    return float(num / (na * nb))


def context_sim(rows, c=3, dims=1024, n=200):
    ids, keys, counts = context_keys(rows, c, dims)
    idf = _idf(rows)
    pos = {i: p for p, i in enumerate(ids)}
    picks = [ids[j] for j in _golden(len(ids), n)]
    others = [ids[j] for j in _golden(len(ids), 4 * n)]
    groups = {"同じ章の離れた所": ([], []), "同じ本の別の章": ([], []), "別の本": ([], [])}
    for i in picks:
        for j in others:
            if i == j:
                continue
            same_book, same_ch = rows[i][0] == rows[j][0], rows[i][0] == rows[j][0] and rows[i][1] == rows[j][1]
            if same_ch and abs(i - j) <= 2 * c:
                continue
            g = "同じ章の離れた所" if same_ch else "同じ本の別の章" if same_book else "別の本"
            groups[g][0].append(float(np.real(np.vdot(keys[pos[i]], keys[pos[j]])) / dims))
            groups[g][1].append(_wcos(counts[pos[i]], counts[pos[j]], idf))
    out = dict(直前の行の数=c, 次元=dims, 選んだ行=len(picks))
    for g, (w, k) in groups.items():
        out[g] = dict(組=len(w), 波の近さの平均=round(float(np.mean(w)), 4) if w else None, 数えの近さの平均=round(float(np.mean(k)), 4) if k else None)
    same, diff_w = groups["同じ章の離れた所"], groups["同じ本の別の章"][0] + groups["別の本"][0]
    diff_k = groups["同じ本の別の章"][1] + groups["別の本"][1]
    if same[0] and diff_w:
        out["同じ章と別の章を分けられる割合"] = dict(波=round(_auc(same[0], diff_w), 4), 数え=round(_auc(same[1], diff_k), 4),
                                         波_同じ本の中だけ=round(_auc(same[0], groups["同じ本の別の章"][0]), 4) if groups["同じ本の別の章"][0] else None,
                                         数え_同じ本の中だけ=round(_auc(same[1], groups["同じ本の別の章"][1]), 4) if groups["同じ本の別の章"][1] else None)
    return out


def chapter_guess(rows, c=3, dims=1024, n=200):
    """直前の c 行から章を当てる。章の節（2 つ組の波の和 / 数え）から、その c 行の分を引いてから比べる。"""
    win = windows(rows, c)
    ids = sorted(win)
    picks = [ids[j] for j in _golden(len(ids), n)]
    tw, tc = T.Tree(rows, "2 つ組の波の和", dims), T.Tree(rows, "数え")
    idf = _idf(rows)
    hit_w = hit_c = hit_b = 0
    for i in picks:
        ci = int(tw.row_chap[i])
        wsum = sum(T.gram_sum(rows[j][3], dims) for j in win[i])
        nodes = tw.c.copy()
        nodes[ci] = nodes[ci] - wsum
        sc = np.real(nodes.conj() @ np.exp(1j * np.angle(wsum))) / (np.linalg.norm(nodes, axis=1) + 1e-9)
        hit_w += int(np.argmax(sc)) == ci
        qc = sum((B.grams(rows[j][3]) for j in win[i]), Counter())
        best, arg = -1.0, -1
        for k, node in enumerate(tc.c):
            v = _wcos(qc, node - qc if k == ci else node, idf)
            if v > best:
                best, arg = v, k
        hit_c += arg == ci
        hit_b += int(tw.chap_book[arg]) == int(tw.chap_book[ci])
    m = max(len(picks), 1)
    return dict(直前の行の数=c, 次元=dims, 選んだ行=len(picks), 章の数=len(tw.chaps), 当てずっぽう=round(1 / len(tw.chaps), 4),
                章を当てる_波の節=round(hit_w / m, 4), 章を当てる_数えの節=round(hit_c / m, 4), 本を当てる_数えの節=round(hit_b / m, 4))


def bound_search(rows, queries, c=3, dims=1024):
    """問いごとに、元の行（問いの語を取った行）の場面を使う。直前の c 行がそろわない元の行の問いは外す。"""
    ids, keys, _ = context_keys(rows, c, dims)
    pos = {i: p for p, i in enumerate(ids)}
    flat = B.FlatWaves(rows, dims)
    scene = np.ones((len(rows), dims), dtype=np.complex64)       # 場面の鍵を作れない行（章の頭）は、鍵 1（結ばない）
    scene[ids] = keys
    leaf = flat.k * scene
    chap = T.layout(rows)[2]
    conds = ("場面無し（平らな検索）", "正解の章の中だけ（上の限り）", "同じ行の場面の鍵（上の限り）", "同じ章の離れた所の鍵", "別の章の鍵", "問いの文から作った鍵")
    recs = {k: [] for k in conds}
    used = 0
    for q in queries:
        r = q["元の行"]
        if r not in pos:
            continue
        far = [i for i in ids if chap[i] == chap[r] and abs(i - r) > 2 * c]
        oth = [i for i in ids if chap[i] != chap[r]]
        if not far or not oth:
            continue
        used += 1
        qk = flat.key(q["問い"])
        truth = sorted(q["正解"])
        rank = lambda sc, good: int(np.sum(sc >= max(sc[i] for i in good))) - int(sum(sc[i] == max(sc[j] for j in good) for i in good)) + 1
        sc = flat.scores(q["問い"])
        recs[conds[0]].append(rank(sc, truth))
        inch = [i for i in truth if chap[i] == chap[r]]
        sc2 = np.where(chap == chap[r], sc, -2.0)
        recs[conds[1]].append(rank(sc2, inch))
        pf = far[int((PHI * (r + 1) * len(far)) % len(far))]
        po = oth[int((PHI * (r + 1) * len(oth)) % len(oth))]
        for name, sk in ((conds[2], scene[r]), (conds[3], scene[pf]), (conds[4], scene[po]), (conds[5], qk)):
            s = np.real(leaf.conj() @ (qk * sk)) / dims
            recs[name].append(rank(s, inch))
    summ = lambda rs: dict(一位=round(sum(x == 1 for x in rs) / max(len(rs), 1), 4), 十位以内=round(sum(x <= 10 for x in rs) / max(len(rs), 1), 4), 順位の真ん中=float(np.median(rs)) if rs else None)
    return dict(直前の行の数=c, 次元=dims, 使った問い=used, 行の合計=len(rows), 結果={k: summ(v) for k, v in recs.items()})
