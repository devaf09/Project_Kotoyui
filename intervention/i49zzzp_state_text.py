"""I49zzzp: 文から状態を読んで、状態の表に入れる（未確定の試し。数えだけ）。

run97（I49zzzo）で、人が付けた観測（作業の状態、移動の状態）をそのまま持つ「状態の表」は対の全部に当たった。
ここでは、その観測の内、状態の欄だけを、文から当てた物に差し替える。1 度に替えるのは 1 つだけにする:
  替える物     履歴の行の「作業の状態」（中断 / 進行中 / 完了 / 無し）と「移動の状態」（到着 / それ以外）
  替えない物   どの作業の行か（作業ID）、場所の名前（移動先・現在地・言及場所）、候補の側の欄。人が付けた物のまま。
なので、これが当たっても「文から席が読めた」とは言えない。言えるのは「状態の言い方は、文字の並びから拾える」まで。

当て方（3 つ。どれも文の文字 2 つ組の数えだけ。教える印は補助表の欄）:
  出やすさの比   状態ごとの出やすさの比（足し 1 のならし）を足す。run98 で、行の少ない状態を答え過ぎる片寄りが出た
                 （行の少ない状態ほど、見た事の無い 2 つ組の出やすさが高くなる作り。確かめの世界でも「到着」を 16/16 当てた）。
  一番近い行     学びの行の内、文字の重なり（cos）が一番大きい行の印をそのまま答える。同点は先に出た行。
  群の真ん中     状態ごとに 2 つ組を足して行の数で割った物と、文の重なり（cos）が一番大きい状態を答える。
学びと評価の分け方: 対を 1 つ抜いて、残りの対の履歴の行で数え、抜いた対の行を当てる（対の 2 問は同じ組で抜く）。
  同じ文が学びの側にも有る行は、文を覚えているだけで当たるので、数を別に出す（「学びに同じ文が有る行」）。
確かめの世界: 学びの側の印を、黄金比の歩みで他の行の印と入れ替える。当たりは、一番多い状態を答えるだけの線まで落ちるはず。

文の見方（run101 で足した。GiNZA で語に切った conllu が要る。辞書や決まりの書き足しは無い）:
  文字 2 つ組    文の文字の並び（run98〜100 はこれ）
  語の全部       見出し語の全部（助詞、助動詞も入れる）
  働きの語だけ   内容語（名詞、固有名詞、動詞、形容詞、副詞、数）を除いた見出し語。「済んだ・止めた」が助動詞や助詞の側に出るなら、ここで当たるはず
  内容語だけ     内容語の見出し語だけ。題材の語（作業や場所の名前）が入る

別の題材で学ぶ形（run102。研究担当の学び用の 24 文: 題材 / 対象 / 文 / 状態。状態は 完了・中断・到着・言及のみ）:
  学びは 24 文だけ。評価は、表の履歴の行の内、人の印が 完了・中断（作業の状態）、到着・予定や提案（移動の状態。「言及のみ」に当てる）の行。
  「何も無い」「進行中」は学びの例に無いので、この形では当てない（状態の有る行を 4 つに分けられるかだけを見る）。
  学びの中だけの確かめ: 題材を 1 つ抜いて、残りの 5 題材で数え、抜いた題材の 4 文を当てる。
  確かめの世界: 学びの印を黄金比で混ぜる（mix）。4 つに 1 つ（.25）辺りまで落ちるはず。
  （run103 は rotate を使ったが、学びの表が題材ごとに同じ順の 4 状態で並んでいて、状態の名前の付け替えにしかなっていなかった。run106 で mix に直した。）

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


CONTENT = ("NOUN", "PROPN", "VERB", "ADJ", "ADV", "NUM")
VIEWS = ("文字 2 つ組", "語の全部", "働きの語だけ", "内容語だけ")


def read_conllu(path):
    """conllu → {sent_id: [(見出し語, UPOS)]}（全部の語。記号は除く）。sent_id は「問|役|行」。"""
    out, sid, toks = {}, None, []
    with open(path, encoding="utf-8") as f:
        for raw in list(f) + [""]:
            ln = raw.rstrip("\n")
            if ln.startswith("# sent_id = "):
                sid, toks = ln[len("# sent_id = "):].strip(), []
            elif ln and not ln.startswith("#"):
                c = ln.split("\t")
                if len(c) >= 4 and c[0].isdigit() and c[3] not in ("PUNCT", "SYM"):
                    toks.append((c[2], c[3]))
            elif not ln and sid is not None:
                out[sid] = toks
                sid = None
    return out


def view(name, sents=None):
    """文の見方 → (問, 行, 文) から数えを返す関数。"""
    if name == VIEWS[0]:
        return lambda q, i, text: K.grams(text)
    keep = {VIEWS[1]: lambda u: True, VIEWS[2]: lambda u: u not in CONTENT, VIEWS[3]: lambda u: u in CONTENT}[name]
    return lambda q, i, text: Counter(l for l, u in sents.get(f"{q}|履歴|{i}", []) if keep(u))


def rows_of(qs, aux, feat=None):
    """問いの履歴の行 → [(問, 行, 文, {欄: 印}, 数え)]。補助表に無い行は除く。"""
    feat = feat or view(VIEWS[0])
    out = []
    for q in qs:
        for i, ln in enumerate(q["履歴"], 1):
            row = aux.get((q["問"], "履歴", i))
            if row is None:
                continue
            text = ln.get("文", "") or ""
            out.append((q["問"], i, text, {c: label(row, c) for c in COLS}, feat(q["問"], i, text)))
    return out


def as_cnt(x):
    return K.grams(x) if isinstance(x, str) else x


def fit(texts, labels):
    """文（または数え）と印 → 数えた物（状態ごとの数、行の数）。"""
    by, n = {}, Counter()
    for t, y in zip(texts, labels):
        by.setdefault(y, Counter()).update(as_cnt(t))
        n[y] += 1
    vocab = set()
    for c in by.values():
        vocab |= set(c)
    return dict(by=by, n=n, v=max(1, len(vocab)))


def guess(model, text):
    """文 → 一番出やすい状態。学びが空なら None。同点は、行の数の多い方、次に名前の順。"""
    if not model["n"]:
        return None
    g = as_cnt(text)
    tot = sum(model["n"].values())
    best = None
    for y in sorted(model["n"], key=lambda k: (-model["n"][k], k)):
        c = model["by"][y]
        den = sum(c.values()) + model["v"]
        s = math.log(model["n"][y] / tot) + sum(k * math.log((c.get(b, 0) + 1) / den) for b, k in g.items())
        if best is None or s > best[0]:
            best = (s, y)
    return best[1]


def guess_near(tr_texts, ys, text):
    """一番近い行の印。学びが空なら None。"""
    g = as_cnt(text)
    best = None
    for t, y in zip(tr_texts, ys):
        c = K.cos(g, t)
        if best is None or c > best[0]:
            best = (c, y)
    return best[1] if best else None


def centers(tr_grams, ys):
    by, n = {}, Counter()
    for g, y in zip(tr_grams, ys):
        by.setdefault(y, Counter()).update(g)
        n[y] += 1
    return {y: {k: v / n[y] for k, v in c.items()} for y, c in by.items()}, n


def guess_center(cn, text):
    """群の真ん中に一番近い状態。同点は、行の数の多い方、次に名前の順。"""
    cen, n = cn
    g = as_cnt(text)
    best = None
    for y in sorted(n, key=lambda k: (-n[k], k)):
        c = K.cos(g, cen[y])
        if best is None or c > best[0]:
            best = (c, y)
    return best[1] if best else None


METHODS = ("出やすさの比", "一番近い行", "群の真ん中")


def rotate(xs):
    """印の並びを、黄金比の歩みで入れ替える（確かめの世界。乱数は使わない）。"""
    n = len(xs)
    if n < 2:
        return list(xs)
    step = max(1, int(math.floor(PHI * n)))
    while math.gcd(step, n) != 1:
        step += 1
    return [xs[(i + step) % n] for i in range(n)]


ROOTS = tuple(r for r in range(2, 200) if int(r ** 0.5) ** 2 != r)


def _order(n, alpha):
    return sorted(range(n), key=lambda i: ((i + 1) * alpha) % 1.0)


def mix(xs, k=1):
    """印の並びを混ぜる（i × 決まった無理数 の小数の順に並べ替える。乱数は使わない）。k=1 は黄金比、k≥2 は ROOTS の平方根。
    rotate は、印が決まった周期で並ぶ表（題材ごとに同じ順の 4 状態など）では、状態の名前の付け替えにしかならない。
    名前の付け替えで変わらない読み方（I49zzzq のつないだ形）の確かめには、こちらを使う。
    注意: 無理数によっては、ほとんど混ざらない（run107〜110 で k × 黄金比 を使い、k=34 は元の並びのままだった）。
    幾つも引く時は mixes を使う（混ざり具合を確かめて、悪い物は捨てる）。"""
    alpha = PHI if k == 1 else ROOTS[k - 2] ** 0.5
    return [xs[j] for j in _order(len(xs), alpha)]


def mix_quality(xs, ys):
    """混ぜる前と後 → (同じ印のままの数, 元の印→先の印 の組で一番多い組の数)。"""
    c = Counter(zip(xs, ys))
    return sum(v for (a, b), v in c.items() if a == b), max(c.values()) if c else 0


def mixes(xs, m=8):
    """混ざり具合の良い混ぜ方を m 個（黄金比と ROOTS の平方根から順に。乱数は使わない）。
    良いと見る基準: 元の印→先の印 のどの組も、均等に混ざった時の数（n ÷ 状態の数の 2 乗）の 1.5 倍（切り捨て、最低 2）以下。
    → [(混ぜた並び, 同じ印のままの数, 一番多い組の数)]"""
    n, c = len(xs), max(1, len(set(xs)))
    lim = max(2, (3 * n) // (2 * c * c))
    out = []
    for alpha in (PHI,) + tuple(r ** 0.5 for r in ROOTS):
        ys = [xs[j] for j in _order(n, alpha)]
        same, top = mix_quality(xs, ys)
        if top <= lim:
            out.append((ys, same, top))
        if len(out) == m:
            break
    return out


def predict(qs, aux, null=False, method=METHODS[0], feat=None):
    """対を 1 つずつ抜いて、履歴の行の状態を当てる。→ (pred, 数)。対に入らない問いは 1 問ずつ抜く。"""
    rows = rows_of(qs, aux, feat)
    group = {}
    for p, members in S.pairs_of(aux).items():
        for q in members:
            group[q] = p
    gid = lambda q: group.get(q, "問:" + q)
    pred = {}
    st = {c: dict(行=0, 当たり=0, 一番多い状態を答える線=0, 学びに同じ文が有る行=0, 同じ文が無い行=0, 同じ文が無い行の当たり=0, 状態ごと={}, 答えた状態の数={}) for c in COLS}
    for g in sorted({gid(r[0]) for r in rows}):
        tr = [r for r in rows if gid(r[0]) != g]
        te = [r for r in rows if gid(r[0]) == g]
        seen = {r[2] for r in tr}
        for c in COLS:
            ys = [r[3][c] for r in tr]
            if null:
                ys = rotate(ys)
            m = fit([r[4] for r in tr], ys)
            major = sorted(m["n"], key=lambda k: (-m["n"][k], k))[0] if m["n"] else None
            tg = [r[4] for r in tr]
            cn = centers(tg, ys)
            for q, i, text, lab, g in te:
                y = guess(m, g) if method == METHODS[0] else guess_near(tg, ys, g) if method == METHODS[1] else guess_center(cn, g)
                st[c]["答えた状態の数"][str(y)] = st[c]["答えた状態の数"].get(str(y), 0) + 1
                k = f"{lab[c]}→{y}"
                st[c].setdefault("取り違え", {})[k] = st[c].setdefault("取り違え", {}).get(k, 0) + 1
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


def measure(qs, aux, feat=None):
    """→ 当て方ごと、本番と確かめの世界ごとに、状態の当たりと、対の数（人の印の表は比べ役）。"""
    pairs = S.pairs_of(aux)
    out = {}
    for method in METHODS:
        out[method] = {}
        for world, null in (("本番", False), ("確かめの世界", True)):
            pred, st = predict(qs, aux, null=null, method=method, feat=feat)
            res = dict(状態の当たり=st)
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
                by = {}
                for cnd in sorted({q["条件"] for q in sel}):
                    ids_c = {q["問"] for q in sel if q["条件"] == cnd}
                    pc = S.pair_score({TEXT: {k: v for k, v in detail[TEXT].items() if k in ids_c}}, {p: v for p, v in pairs.items() if set(v) <= ids_c})[TEXT]
                    hs = [detail[TEXT][k] for k in ids_c]
                    by[cnd] = dict(問の数=len(hs), 当たり=int(sum(h == 1.0 for h in hs)), 同点=int(sum(h == 0.5 for h in hs)), 外れ=int(sum(h == 0.0 for h in hs)), 対の数=pc["対の数"], 両方当たり=pc["両方当たり"])
                res[name][TEXT]["条件ごと"] = by
            out[method][world] = res
    return out


TRAIN_STATES = ("完了", "中断", "到着", "言及のみ")
MENTION = ("予定・提案",)


def read_train(path):
    """学び用の例（タブ区切り。題材 / 対象 / 文 / 状態）→ [(題材, 文, 状態)]。"""
    import csv
    with open(path, encoding="utf-8", newline="") as f:
        return [((r.get("題材") or "").strip(), (r.get("文") or "").strip(), (r.get("状態") or "").strip()) for r in csv.DictReader(f, delimiter="\t")]


def targets(qs, aux):
    """表の履歴の行の内、状態の有る行 → [(文, 印)]。同じ文と印の組は 1 度だけ数える（対の 2 問は履歴が重なるので）。"""
    out, seen = [], set()
    for q in qs:
        for i, ln in enumerate(q["履歴"], 1):
            row = aux.get((q["問"], "履歴", i))
            if row is None:
                continue
            labs = []
            if row.get("作業の状態") in ("完了", "中断"):
                labs.append(row["作業の状態"])
            mv = row.get("移動の状態", "")
            if mv == ARRIVE:
                labs.append(ARRIVE)
            elif mv in MENTION:
                labs.append("言及のみ")
            text = ln.get("文", "") or ""
            for y in labs:
                if (text, y) not in seen:
                    seen.add((text, y))
                    out.append((text, y))
    return out


def _score(tr_g, tr_y, te, method):
    """→ dict(行, 当たり, 状態ごと, 答えた状態の数)。"""
    m, cn = fit(tr_g, tr_y), centers(tr_g, tr_y)
    st = dict(行=0, 当たり=0, 状態ごと={}, 答えた状態の数={})
    for g, lab in te:
        y = guess(m, g) if method == METHODS[0] else guess_near(tr_g, tr_y, g) if method == METHODS[1] else guess_center(cn, g)
        st["行"] += 1
        st["当たり"] += y == lab
        e = st["状態ごと"].setdefault(lab, dict(行=0, 当たり=0))
        e["行"] += 1
        e["当たり"] += y == lab
        st["答えた状態の数"][str(y)] = st["答えた状態の数"].get(str(y), 0) + 1
    st["当たりの割合"] = round(st["当たり"] / st["行"], 4) if st["行"] else None
    return st


def transfer(train, qs, aux):
    """別の題材の例で学んで、表の状態の有る行を当てる。→ 当て方ごとに、学びの中（題材を 1 つ抜く）、表への当てはめ、確かめの世界。"""
    tr_g = [K.grams(t) for _, t, _ in train]
    tr_y = [y for _, _, y in train]
    te = [(K.grams(t), y) for t, y in targets(qs, aux)]
    topics = sorted({d for d, _, _ in train})
    out = dict(学びの文=len(train), 学びの状態ごと=dict(Counter(tr_y)), 題材=len(topics), 表の状態の有る行=len(te), 表の状態ごと=dict(Counter(y for _, y in te)), 当て方={})
    for method in METHODS[1:]:
        res = {}
        for world, ys in (("本番", tr_y), ("確かめの世界", mix(tr_y))):
            inner = dict(行=0, 当たり=0)
            for d in topics:
                a = [(g, y) for (dd, _, _), g, y in zip(train, tr_g, ys) if dd != d]
                b = [(g, y0) for (dd, _, _), g, y0 in zip(train, tr_g, tr_y) if dd == d]
                r = _score([g for g, _ in a], [y for _, y in a], b, method)
                inner["行"] += r["行"]
                inner["当たり"] += r["当たり"]
            inner["当たりの割合"] = round(inner["当たり"] / inner["行"], 4) if inner["行"] else None
            res[world] = dict(学びの中_題材を抜く=inner, 表へ=_score(tr_g, ys, te, method))
        out["当て方"][method] = res
    return out
