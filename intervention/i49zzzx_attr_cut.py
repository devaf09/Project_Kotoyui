"""I49zzzx: 人が話した話し合いの場面の切れ目を、語板の属性で、直前の窓と直後の窓を比べて拾えるか（研究担当の助言 = 掲示板 #70 の Q24 (3)。未確定の試し）。

108 節（run133・run134）で、文字の重なり・新しさ・発話の端・話し手の交代は、切れ目をほとんど拾えなかった（.53〜.61）。ここでは発話を語（GiNZA の見出し語。内容語だけ）に切り、
窓（続いた B 発話）を、見出し語の数えと、語板の属性の向きの和で表して、直前の窓と直後の窓の近さを比べる。近さが低い所を切れ目と見る。
これは後から見る形（切れ目の後の B 発話も見る）。先読み無しで「今、切れた」と気付く形とは別の問い。
対話 = [(話題の印, 発話の文)]。語 = 発話ごとの [(見出し語, UPOS, かぎの中か)]。印は採点にだけ使う。
読み方（READS）:
  文字の数え         文字 2 つ組の数えの cos（run133 と同じ物。比べ役）
  見出し語           内容語の見出し語の数えの cos
  属性               内容語の属性の向き（大きさ 1）の和の cos。同じ語は同じ向きなので、見出し語の一致も入る
  属性を入れ替えた   語どうしで属性の向きを入れ替えた物（黄金比の歩みの並べ替え）。同じ語は同じ向きのままなので、見出し語の一致だけが残る。属性の中身の比べ役
  見出し語 + 属性    見出し語の cos と属性の cos の平均
数える物:
  切れ目と途中を分けられる割合（半々 = .5）。全部の位置で 1 つ。
  同じ対話・同じ「話し手が替わったか」の中だけで比べた割合（研究担当の言う比べ方。切れ目は話し手の交代と一緒に起きやすいので、その分を除く）。
  窓に内容語が 1 つも無い位置の数（近さ 0 に成る）。
  「先を予測する」二択の対（I49zzzw）に、同じ読み方を当てた時の当たり。
乱数は使わない。手で置いた物: 窓の幅（1・3・5）、使う品詞（I49zzzl と同じ）、近さ = cos、属性の足し方（語ごとに大きさ 1 にして足す）。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzk_text_scene as K
import i49zzzl_word_scene as L
import i49zzzn_return as R
import i49zzzv_word_gate as G
import i49zzzw_next as N

READS = ("文字の数え", "見出し語", "属性", "属性を入れ替えた", "見出し語 + 属性")
WIDTHS = (1, 3, 5)


def _unit(v):
    if v is None:
        return None
    v = np.real(np.asarray(v)).astype(np.float32)
    n = float(np.linalg.norm(v))
    return v / n if n > 0 else None


def word_vectors(toks, attr_of):
    """→ ({(見出し語, UPOS): 向き}, 入れ替えた物)。属性の有る語だけ。入れ替えは、語の並び（名前の順）の上で黄金比の歩み。"""
    words = sorted({(t[0], t[1]) for dlg in toks for u in dlg for t in u})
    have = [(w, _unit(attr_of(w))) for w in words]
    have = [(w, v) for w, v in have if v is not None]
    own = {w: v for w, v in have}
    if len(have) < 2:
        return own, dict(own), len(words)
    perm = G.golden_perm(len(have))
    return own, {have[i][0]: have[int(perm[i])][1] for i in range(len(have))}, len(words)


def utter_reps(dialogues, toks, attr_of):
    """→ 対話ごと・発話ごとの dict(文字, 見出し語, 属性, 入れ替え) と、語の数え（語の種類, 属性の有る語の種類, 内容語の無い発話）。"""
    own, swapped, n_words = word_vectors(toks, attr_of)
    out, empty = [], 0
    for dlg, tk in zip(dialogues, toks):
        rows = []
        for (_, text), u in zip(dlg, tk):
            vs = [own[(t[0], t[1])] for t in u if (t[0], t[1]) in own]
            ws = [swapped[(t[0], t[1])] for t in u if (t[0], t[1]) in swapped]
            rows.append(dict(文字=K.grams(text), 見出し語=Counter(t[0] for t in u), 属性=np.sum(vs, axis=0) if vs else None, 入れ替え=np.sum(ws, axis=0) if ws else None))
            empty += not u
        out.append(rows)
    return out, dict(語の種類=n_words, 属性の有る語の種類=len(own), 内容語の無い発話=empty, 発話=sum(len(d) for d in dialogues))


def window(rows, a, b):
    cnt = lambda key: sum((r[key] for r in rows[a:b]), Counter())
    def vec(key):
        vs = [r[key] for r in rows[a:b] if r[key] is not None]
        return np.sum(vs, axis=0) if vs else None
    return dict(文字=cnt("文字"), 見出し語=cnt("見出し語"), 属性=vec("属性"), 入れ替え=vec("入れ替え"))


def near(x, y, read):
    if read == "文字の数え":
        return L.cos_cnt(x["文字"], y["文字"])
    if read == "見出し語":
        return L.cos_cnt(x["見出し語"], y["見出し語"])
    if read == "属性":
        return L.cos_vec(x["属性"], y["属性"])
    if read == "属性を入れ替えた":
        return L.cos_vec(x["入れ替え"], y["入れ替え"])
    return (L.cos_cnt(x["見出し語"], y["見出し語"]) + L.cos_vec(x["属性"], y["属性"])) / 2


def _wins(pos, neg):
    """→ (pos が neg を上回った組の数（同点は半分）, 組の数)。"""
    if not len(pos) or not len(neg):
        return 0.0, 0
    neg = np.sort(np.asarray(neg, dtype=np.float64))
    pos = np.asarray(pos, dtype=np.float64)
    lo, hi = np.searchsorted(neg, pos, side="left"), np.searchsorted(neg, pos, side="right")
    return float(np.sum(lo + 0.5 * (hi - lo))), len(pos) * len(neg)


def boundary(dialogues, speakers, reps, widths=WIDTHS):
    """→ [dict(読み方, 幅, 切れ目, 途中, 分けられる割合, 同じ対話・同じ話し手の交代の中で, 近さが 0 の位置)]。"""
    out = []
    for B in widths:
        wins = [(d, s, window(rows, s - B, s), window(rows, s, s + B)) for d, rows in enumerate(reps) for s in range(B, len(rows) - B + 1)]
        for r in READS:
            cells, allcut, allmid, zero = {}, [], [], 0
            for d, s, before, after in wins:
                c = near(before, after, r)
                zero += c == 0.0
                tags, sp = dialogues[d], speakers[d]
                cut = tags[s][0] != tags[s - 1][0]
                (allcut if cut else allmid).append(-c)
                cells.setdefault((d, sp[s] != sp[s - 1]), ([], []))[0 if cut else 1].append(-c)
            w = n = 0.0
            for cut, mid in cells.values():
                a, b = _wins(cut, mid)
                w, n = w + a, n + b
            out.append({"読み方": r, "幅": B, "切れ目": len(allcut), "途中": len(allmid), "分けられる割合": R._auc(allcut, allmid),
                        "同じ対話・同じ話し手の交代の中で": round(w / n, 4) if n else None, "近さが 0 の位置": zero})
    return out


def cut_hits(tags, rows, widths=WIDTHS, slack=(0, 1)):
    """1 本の並び（本の行など）で、近さが低い位置を「切れ目の数」だけ選び、人が付けた切れ目に当たった数を数える（研究担当の数え方 = 掲示板 #76: 厳密一致と、前後 1 行を許す場合を並べる。先頭の 0 は切れ目に数えない）。
    tags = 行ごとの場面の印。rows = utter_reps の 1 対話ぶん。選ぶ数 = 測れる範囲に有る切れ目の数（正解の数を教えている。上限寄りの数え方）。
    → [dict(読み方, 幅, 切れ目, 位置, 許す幅ごと={幅: dict(当たり, 等間隔に置いた時, でたらめの見込み)}, 分けられる割合)]。
    当たりは、選んだ位置と切れ目を 1 対 1 で結べた数（近い順に結ぶ）。等間隔 = 同じ数を等間隔に置いた比べ役。"""
    n, out = len(rows), []

    def matched(picks, cuts, w):
        left, hit = sorted(cuts), 0
        for p in sorted(picks):
            near_ = [c for c in left if abs(c - p) <= w]
            if near_:
                left.remove(min(near_, key=lambda c: (abs(c - p), c)))
                hit += 1
        return hit

    for B in widths:
        pos = list(range(B, n - B + 1))
        cuts = [s for s in pos if tags[s] != tags[s - 1]]
        k = len(cuts)
        even = [pos[int((i + 0.5) * len(pos) / k)] for i in range(k)] if k else []
        for r in READS:
            c = np.array([near(window(rows, s - B, s), window(rows, s, s + B), r) for s in pos], dtype=np.float32)
            picks = [pos[i] for i in np.argsort(c, kind="stable")[:k].tolist()]
            cutset = set(cuts)
            row = {"読み方": r, "幅": B, "切れ目": k, "位置": len(pos), "許す幅ごと": {},
                   "分けられる割合": R._auc([-float(v) for s, v in zip(pos, c) if s in cutset], [-float(v) for s, v in zip(pos, c) if s not in cutset])}
            for w in slack:
                row["許す幅ごと"][str(w)] = {"当たり": matched(picks, cuts, w), "等間隔に置いた時": matched(even, cuts, w),
                                          "でたらめの見込み": round(k * min(1.0, k * (2 * w + 1) / len(pos)), 2) if pos else None}
            out.append(row)
    return out


def next_pairs(dialogues, speakers, reps, grid=((3, 3, 0), (3, 1, 0), (5, 3, 0))):
    """I49zzzw の二択の対に、同じ読み方を当てる。→ [dict(履歴の幅, 候補の幅, 先読みの距離, 種類ごと={種類: dict(対, 読み方={読み方: dict(問いごとの当たり, 対の両方当たり, 確かめの世界, 同点の問い)})})]。"""
    out = []
    f = lambda xs: round(float(np.mean(xs)), 4) if len(xs) else None
    for W, B, D in grid:
        prs, _ = N.build(dialogues, speakers, W, B, D)
        row = dict(履歴の幅=W, 候補の幅=B, 先読みの距離=D, 種類ごと={})
        for k in N.KINDS:
            ps = prs[k]
            row["種類ごと"][k] = dict(対=len(ps), 読み方={})
            if not ps:
                continue
            sh = R.golden_shift(len(ps))
            H = [(window(reps[p["d"]], p["t1"] - W, p["t1"]), window(reps[p["d"]], p["t2"] - W, p["t2"])) for p in ps]
            C = [(window(reps[p["d"]], p["t1"] + D, p["t1"] + D + B), window(reps[p["d"]], p["t2"] + D, p["t2"] + D + B)) for p in ps]
            for r in READS:
                real, null = [], []
                for i in range(len(ps)):
                    a, b = C[i]
                    for hs, bag in ((H[i], real), (H[sh[i]], null)):
                        bag.append((N._pick(near(hs[0], a, r), near(hs[0], b, r)), N._pick(near(hs[1], b, r), near(hs[1], a, r))))
                row["種類ごと"][k]["読み方"][r] = dict(問いごとの当たり=f([v for x in real for v in x]), 対の両方当たり=f([x[0] == 1 and x[1] == 1 for x in real]),
                                                   確かめの世界=f([v for x in null for v in x]), 同点の問い=sum(v == 0.5 for x in real for v in x), 揺れ=round(0.5 / (2 * len(ps)) ** 0.5, 4))
        out.append(row)
    return out
