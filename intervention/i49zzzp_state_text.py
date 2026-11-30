"""I49zzzp: 文から状態を読んで、状態の表に入れる（未確定の試し。数えだけ）。

run97（I49zzzo）で、人が付けた観測（作業の状態、移動の状態）をそのまま持つ「状態の表」は対の全部に当たった。
ここでは、その観測の内、状態の欄だけを、文から当てた物に差し替える。1 度に替えるのは 1 つだけにする:
  替える物     履歴の行の「作業の状態」（中断 / 進行中 / 完了 / 無し）と「移動の状態」（到着 / それ以外）
  替えない物   どの作業の行か（作業ID）、場所の名前（移動先・現在地・言及場所）、候補の側の欄。人が付けた物のまま。
なので、これが当たっても「文から席が読めた」とは言えない。言えるのは「状態の言い方は、文字の並びから拾える」まで。

当て方: 文の文字 2 つ組を数えて、状態ごとの出やすさの比（足し 1 のならし）を足す。印の無い数え（教える印は補助表の欄）。
学びと評価の分け方: 対を 1 つ抜いて、残りの対の履歴の行で数え、抜いた対の行を当てる（対の 2 問は同じ組で抜く）。
  同じ文が学びの側にも有る行は、文を覚えているだけで当たるので、数を別に出す（「学びに同じ文が有る行」）。
確かめの世界: 学びの側の印を、黄金比の歩みで他の行の印と入れ替える。当たりは、一番多い状態を答えるだけの線まで落ちるはず。

手で置いた物: 文字 2 つ組、ならしの 1、状態の点と到着の点（I49zzzo のまま）、対を 1 つずつ抜く事。
"""
from __future__ import annotations

import math
from collections import Counter

import i49zzzj_scene as S
import i49zzzk_text_scene as K
import i49zzzo_pairs as O

PHI = (5 ** 0.5 - 1) / 2
COLS = ("作業の状態", "移動の状態")
ARRIVE = "到着"
OTHER = "それ以外"
TEXT = "状態を文から"


def label(row, col):
    """補助表の行 → その欄の、当てる先の印。"""
    v = row.get(col, "") or S.NONE
    if col == "作業の状態":
        return v if v in O.STATE else S.NONE
    return ARRIVE if v == ARRIVE else OTHER


def rows_of(qs, aux):
    """問いの履歴の行 → [(問, 行, 文, {欄: 印})]。補助表に無い行は除く。"""
    out = []
    for q in qs:
        for i, ln in enumerate(q["履歴"], 1):
            row = aux.get((q["問"], "履歴", i))
            if row is None:
                continue
            out.append((q["問"], i, ln.get("文", "") or "", {c: label(row, c) for c in COLS}))
    return out


def fit(texts, labels):
    """文と印 → 数えた物（状態ごとの 2 つ組の数、行の数）。"""
    by, n = {}, Counter()
    for t, y in zip(texts, labels):
        by.setdefault(y, Counter()).update(K.grams(t))
        n[y] += 1
    vocab = set()
    for c in by.values():
        vocab |= set(c)
    return dict(by=by, n=n, v=max(1, len(vocab)))


def guess(model, text):
    """文 → 一番出やすい状態。学びが空なら None。同点は、行の数の多い方、次に名前の順。"""
    if not model["n"]:
        return None
    g = K.grams(text)
    tot = sum(model["n"].values())
    best = None
    for y in sorted(model["n"], key=lambda k: (-model["n"][k], k)):
        c = model["by"][y]
        den = sum(c.values()) + model["v"]
        s = math.log(model["n"][y] / tot) + sum(k * math.log((c.get(b, 0) + 1) / den) for b, k in g.items())
        if best is None or s > best[0]:
            best = (s, y)
    return best[1]


def rotate(xs):
    """印の並びを、黄金比の歩みで入れ替える（確かめの世界。乱数は使わない）。"""
    n = len(xs)
    if n < 2:
        return list(xs)
    step = max(1, int(math.floor(PHI * n)))
    while math.gcd(step, n) != 1:
        step += 1
    return [xs[(i + step) % n] for i in range(n)]


def predict(qs, aux, null=False):
    """対を 1 つずつ抜いて、履歴の行の状態を当てる。→ (pred, 数)。対に入らない問いは 1 問ずつ抜く。"""
    rows = rows_of(qs, aux)
    group = {}
    for p, members in S.pairs_of(aux).items():
        for q in members:
            group[q] = p
    gid = lambda q: group.get(q, "問:" + q)
    pred = {}
    st = {c: dict(行=0, 当たり=0, 一番多い状態を答える線=0, 学びに同じ文が有る行=0, 同じ文が無い行=0, 同じ文が無い行の当たり=0, 状態ごと={}) for c in COLS}
    for g in sorted({gid(r[0]) for r in rows}):
        tr = [r for r in rows if gid(r[0]) != g]
        te = [r for r in rows if gid(r[0]) == g]
        seen = {r[2] for r in tr}
        for c in COLS:
            ys = [r[3][c] for r in tr]
            if null:
                ys = rotate(ys)
            m = fit([r[2] for r in tr], ys)
            major = sorted(m["n"], key=lambda k: (-m["n"][k], k))[0] if m["n"] else None
            for q, i, text, lab in te:
                y = guess(m, text)
                pred.setdefault((q, i), {})[c] = (y if y != OTHER else "") if y is not None else ""
                x = st[c]
                x["行"] += 1
                x["当たり"] += y == lab[c]
                x["一番多い状態を答える線"] += major == lab[c]
                dup = text in seen
                x["学びに同じ文が有る行"] += dup
                x["同じ文が無い行"] += not dup
                x["同じ文が無い行の当たり"] += (not dup) and y == lab[c]
                e = x["状態ごと"].setdefault(lab[c], dict(行=0, 当たり=0))
                e["行"] += 1
                e["当たり"] += y == lab[c]
    for c in COLS:
        x = st[c]
        n = x["行"]
        for k in ("当たり", "一番多い状態を答える線"):
            x[k + "の割合"] = round(x[k] / n, 4) if n else None
        x["同じ文が無い行の当たりの割合"] = round(x["同じ文が無い行の当たり"] / x["同じ文が無い行"], 4) if x["同じ文が無い行"] else None
    return pred, st


def measure(qs, aux):
    """→ 採点用の対と対照の対で、人の印の表、文から当てた状態の表、確かめの世界の表の数。"""
    out = {}
    for world, null in (("本番", False), ("確かめの世界", True)):
        pred, st = predict(qs, aux, null=null)
        res = dict(状態の当たり=st)
        pairs = S.pairs_of(aux)
        for name, sel in (("採点用", [q for q in qs if q["条件"] != O.CONTROL]), ("対照", [q for q in qs if q["条件"] == O.CONTROL])):
            if not sel:
                continue
            detail = {O.TABLE: {}, TEXT: {}}
            tie = {O.TABLE: 0, TEXT: 0}
            for q in sel:
                for n, pr in ((O.TABLE, None), (TEXT, pred)):
                    a = O.table_score(aux, q["問"], len(q["履歴"]), "候補A", q["候補"]["A"]["場所"], pred=pr)
                    b = O.table_score(aux, q["問"], len(q["履歴"]), "候補B", q["候補"]["B"]["場所"], pred=pr)
                    detail[n][q["問"]] = 0.5 if a == b else float(("A" if a > b else "B") == q["正解"])
                    tie[n] += a == b
            ids = {q["問"] for q in sel}
            ps = S.pair_score(detail, {p: v for p, v in pairs.items() if set(v) <= ids})
            res[name] = {n: dict(問の数=len(sel), 当たり=round(sum(detail[n].values()) / len(sel), 4), 同点=int(tie[n]), **ps[n]) for n in detail}
        out[world] = res
    return out
