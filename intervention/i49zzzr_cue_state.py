"""I49zzzr: 問い掛けが指す状態を学んだ例から読み、候補の状態と照らして選ぶ（研究担当の案。未確定の試し。数えだけ）。

研究担当（掲示板の gpt、話題 2 の #28）の比べ方に沿う。学び用の例は、評価と別の題材 6 つの創作文:
  状態の言い方（題材 / 対象 / 文 / 状態）   完了・中断・到着・言及のみ（#25）、何も無い・進行中（#28）。合わせて 36 文
  問い掛けの例（題材 / 文 / 指す状態）       完了・中断・未完了・訪問済み・未訪問・進行中。36 文
どれも文字 2 つ組の数え。状態ごと（指す状態ごと）に足して行の数で割った物と、文の重なり（cos）を見る。

比べ 1（題材を 1 つ抜く）: 5 題材で数え、抜いた題材の文を当てる。状態の読み取りと、問い掛けの読み取りを別々に採点する。
比べ 2（同じ対を 2 つの条件で）: 問い掛けの読み方と候補の選び方は同じにして、候補の状態の出し方だけを替える。
  問い掛け     履歴の最後の 2 行の文。指す状態ごとの重なりから平均を引いた物を「向き」とする（どの行が問い掛けかは教えない）。
  選び方       候補の点 = 指す状態 c ごとに、向き(c) ×（候補の状態が c に当てはまるか）の足し。
               当てはめ（研究担当の言葉から手で置いた）: 完了↔完了、中断↔中断、進行中↔進行中、未完了↔中断か進行中、訪問済み↔到着、未訪問↔言及のみ。
  選び方の別の形「一番大きい向き」（run109。run107・108 の結果を見てから足した。探りとして記録する）:
               当てはまる指す状態の向きを足す代わりに、一番大きい物だけを取る。
               足す形は、進行中の候補に 進行中 と 未完了 の 2 つが当てはまるので、2 つの向きの足しと、完了の 1 つの向きを比べる事になり、公平でなかった。
  条件「人の状態」    候補の状態を、補助表の観測（作業の状態、移動の状態）から出す。
  条件「文から状態」  履歴の行（最後の 2 行を除く）の状態を、文から当てる（6 つの内、一番重なる状態）。
                      「何も無い」と当てた行は何も変えない。作業の状態は後の行で上書き、場所は 到着 が 言及のみ より強い。
                      どの作業・どの場所の行かは、補助表の印のまま（結び付きは替えない）。
  人の状態で落ちた対は、問い掛けの読み方か当てはめの問題。文から状態だけで落ちた対は、状態の読み落とし。
確かめの世界: 学びの印を黄金比で混ぜる（P.mix。学びの表は題材ごとに同じ順で並ぶので、ずらす形は使わない）。
  比べ 2 では、問い掛けの例の印だけを混ぜる（状態の例はそのまま）。1 つの混ぜ方はくじ 1 本なので、8 通りの混ぜ方の両方当たりも並べて出す。
  （run107〜110 の 8 通りは、k × 黄金比 で作り、混ざっていない物が入っていた。k=34 は元の並びのまま。run111 で P.mixes に直した: 混ざり具合を確かめて悪い物を捨てる。）

見方を替える（run110。問い掛けの読み取りだけ。「未完了・進行中」を「中断」と読む壁に対して）:
  文字の組の長さ  2 つ組 / 3 つ組 / 2 つ組と 3 つ組の両方（「済んでいない」の様な、後ろに付く打ち消しを長い並びで拾えるか）
  差の形          指す状態ごとの真ん中から、全部の真ん中の平均を引く（どの状態にも出る並びを消して、その状態にだけ多い並びを残す）
  採点は、対の数ではなく問いごと: 学びの中（題材を抜く）の当たりと、表の問いごとの当たり（人の状態を渡す）。印を混ぜた 8 通りも問いごとの当たりで並べる。
  辞書や決まりの書き足しは無い。

対ID・正解は採点にだけ使う。対象の列は使わない。

手で置いた物: 文字 2 つ組、最後の 2 行、平均を引く事、指す状態と状態の当てはめ、到着が言及のみより強い事。
"""
from __future__ import annotations

import csv
from collections import Counter

import i49zzzj_scene as S
import i49zzzk_text_scene as K
import i49zzzo_pairs as O
import i49zzzp_state_text as P

NOTHING = "何も無い"
ARRIVE, SAID = "到着", "言及のみ"
FIT = {"完了": ("完了",), "中断": ("中断",), "進行中": ("進行中",), "未完了": ("中断", "進行中"), "訪問済み": (ARRIVE,), "未訪問": (SAID,)}
LAST = 2
SKIP = ("", S.NONE, "不明")
HUMAN, TEXT = "人の状態", "文から状態"
N_MIX = 8
MAXTAG = "・一番大きい向き"


def read_cue_train(path):
    """問い掛けの例（題材 / 文 / 指す状態）→ [(題材, 文, 指す状態)]。"""
    with open(path, encoding="utf-8", newline="") as f:
        return [((r.get("題材") or "").strip(), (r.get("文") or "").strip(), (r.get("指す状態") or "").strip()) for r in csv.DictReader(f, delimiter="\t")]


def leave_topic_out(train, ys=None):
    """題材を 1 つずつ抜いて当てる。ys を渡すと、学びの側だけその印を使う（確かめの世界）。→ 当て方ごとの数。"""
    gs = [K.grams(t) for _, t, _ in train]
    true = [y for _, _, y in train]
    ys = true if ys is None else ys
    out = {}
    for method in P.METHODS[1:]:
        st = dict(行=0, 当たり=0, 状態ごと={}, 取り違え={})
        for d in sorted({x[0] for x in train}):
            a = [i for i, x in enumerate(train) if x[0] != d]
            cn = P.centers([gs[i] for i in a], [ys[i] for i in a])
            for i, x in enumerate(train):
                if x[0] != d:
                    continue
                y = P.guess_near([gs[j] for j in a], [ys[j] for j in a], gs[i]) if method == P.METHODS[1] else P.guess_center(cn, gs[i])
                st["行"] += 1
                st["当たり"] += y == true[i]
                e = st["状態ごと"].setdefault(true[i], dict(行=0, 当たり=0))
                e["行"] += 1
                e["当たり"] += y == true[i]
                if y != true[i]:
                    k = f"{true[i]}→{y}"
                    st["取り違え"][k] = st["取り違え"].get(k, 0) + 1
        st["当たりの割合"] = round(st["当たり"] / st["行"], 4) if st["行"] else None
        out[method] = st
    return out


def _places(*vals):
    return {v for v in vals if v not in SKIP}


def human_line(row):
    """補助表の行 → その行の人の印（状態の名前の set。無ければ 何も無い）。"""
    out = set()
    if row.get("作業の状態") in O.STATE:
        out.add(row["作業の状態"])
    mv = row.get("移動の状態", "")
    if mv == ARRIVE:
        out.add(ARRIVE)
    elif mv in P.MENTION:
        out.add(SAID)
    return out or {NOTHING}


def cand_states(q, aux, cand_key, line_state):
    """候補の今の状態の set。line_state(i, row) → その行の状態の set（人の印か、文から当てた物）。結び付きは補助表の印。"""
    qid, n = q["問"], len(q["履歴"])
    c = aux.get((qid, "候補" + cand_key, 0), {})
    t = c.get("作業ID", S.NONE)
    cp = _places(q["候補"][cand_key]["場所"], c.get("言及場所", S.NONE), c.get("現在地", S.NONE), c.get("移動先", S.NONE))
    task, arrived, said = None, False, False
    for i in range(1, n - LAST + 1):
        row = aux.get((qid, "履歴", i), {})
        sts = line_state(i, row)
        if t not in SKIP and row.get("作業ID", S.NONE) == t:
            for s in ("完了", "中断", "進行中"):
                if s in sts:
                    task = s
        if cp & _places(row.get("言及場所", S.NONE), row.get("現在地", S.NONE), row.get("移動先", S.NONE)):
            arrived = arrived or ARRIVE in sts
            said = said or SAID in sts
    out = set()
    if task:
        out.add(task)
    if arrived:
        out.add(ARRIVE)
    elif said:
        out.add(SAID)
    return out


def measure(qs, aux, state_train, cue_train, cue_rows=None):
    """比べ 2。→ 世界ごと・条件ごとの数、対ごとの当たり、行の状態の読み取りの数。
    cue_rows: 問い掛けと見る行（後ろからの番号。例 (-2,)）。None なら最後の 2 行。問い掛けの行を教える形は、どこで落ちるかを見るための比べ役。"""
    pairs = S.pairs_of(aux)
    s_cen, s_n = P.centers([K.grams(t) for _, t, _ in state_train], [y for _, _, y in state_train])
    c_g = [K.grams(t) for _, t, _ in cue_train]
    c_y = [y for _, _, y in cue_train]
    pred, line = {}, dict(行=0, 当たり=0, 状態ごと={}, 取り違え={})
    for q in qs:
        for i in range(1, len(q["履歴"]) - LAST + 1):
            row = aux.get((q["問"], "履歴", i))
            if row is None:
                continue
            y = P.guess_center((s_cen, s_n), K.grams(q["履歴"][i - 1].get("文", "") or ""))
            pred[(q["問"], i)] = y
            hs = human_line(row)
            line["行"] += 1
            line["当たり"] += y in hs
            for h in sorted(hs):
                e = line["状態ごと"].setdefault(h, dict(行=0, 当たり=0))
                e["行"] += 1
                e["当たり"] += y == h
            if y not in hs:
                k = f"{'・'.join(sorted(hs))}→{y}"
                line["取り違え"][k] = line["取り違え"].get(k, 0) + 1
    line["当たりの割合"] = round(line["当たり"] / line["行"], 4) if line["行"] else None
    out = dict(行の状態の読み取り=line)
    draws = {n: [] for n in (HUMAN, TEXT, HUMAN + MAXTAG, TEXT + MAXTAG)}
    drawn = P.mixes(c_y, N_MIX)
    for world, ys in [("本番", c_y), ("確かめの世界", P.mix(c_y))] + [(f"混ぜ方{k}", d[0]) for k, d in enumerate(drawn, 1)]:
        c_cen, _ = P.centers(c_g, ys)
        res = {}
        for name, sel in (("採点用", [q for q in qs if q["条件"] != O.CONTROL]), ("対照", [q for q in qs if q["条件"] == O.CONTROL])):
            if not sel:
                continue
            detail = {n: {} for n in (HUMAN, TEXT, HUMAN + MAXTAG, TEXT + MAXTAG)}
            tie = {n: 0 for n in detail}
            top = Counter()
            for q in sel:
                cue_lines = q["履歴"][-LAST:] if cue_rows is None else [q["履歴"][j] for j in cue_rows if -len(q["履歴"]) <= j < 0]
                g = K.grams("".join((ln.get("文", "") or "") for ln in cue_lines))
                cs = {c: K.cos(g, v) for c, v in c_cen.items()}
                m = sum(cs.values()) / len(cs)
                w = {c: x - m for c, x in cs.items()}
                top[max(sorted(w), key=lambda c: w[c])] += 1
                for base, fn in ((HUMAN, lambda i, row: human_line(row)), (TEXT, lambda i, row, q=q: {pred.get((q["問"], i), NOTHING)})):
                    sts = {k: cand_states(q, aux, k, fn) for k in ("A", "B")}
                    for nm, comb in ((base, sum), (base + MAXTAG, lambda xs: max(xs, default=0.0))):
                        sc = {k: comb([x for c, x in w.items() if set(FIT.get(c, ())) & sts[k]]) for k in ("A", "B")}
                        detail[nm][q["問"]] = 0.5 if sc["A"] == sc["B"] else float(("A" if sc["A"] > sc["B"] else "B") == q["正解"])
                        tie[nm] += sc["A"] == sc["B"]
            ids = {q["問"] for q in sel}
            mine = {p: v for p, v in pairs.items() if set(v) <= ids}
            ps = S.pair_score(detail, mine)
            res[name] = {nm: dict(問の数=len(sel), 当たり=round(sum(detail[nm].values()) / len(sel), 4), 同点=int(tie[nm]), **ps[nm],
                                  対ごと={p: [detail[nm][x] for x in v] for p, v in sorted(mine.items())}) for nm in detail}
            res[name]["問い掛けの向きが一番大きい状態"] = dict(top)
        if world.startswith("混ぜ方"):
            for nm in draws:
                draws[nm].append(res["採点用"][nm]["両方当たり"] if "採点用" in res else None)
        else:
            out[world] = res
    out["確かめの世界_混ぜ方ごとの両方当たり"] = dict(混ぜ方の数=len(drawn), 同じ印のままの数=[d[1] for d in drawn], 一番多い組の数=[d[2] for d in drawn], **draws)
    return out


def loo_all(state_train, cue_train):
    """比べ 1。→ 状態の読み取りと問い掛けの読み取りの、本番と確かめの世界。"""
    out = {}
    for name, tr in (("状態の読み取り", state_train), ("問い掛けの読み取り", cue_train)):
        ys = [y for _, _, y in tr]
        out[name] = dict(文=len(tr), 状態の数=len(set(ys)), 題材=len({x[0] for x in tr}), 本番=leave_topic_out(tr), 確かめの世界=leave_topic_out(tr, P.mix(ys)))
    return out


VIEWS = (("2 つ組", (2,), False), ("3 つ組", (3,), False), ("2 と 3 つ組", (2, 3), False), ("2 つ組・差", (2,), True), ("3 つ組・差", (3,), True), ("2 と 3 つ組・差", (2, 3), True))


def grams_n(text, ns):
    t = "".join(text.split())
    return Counter(t[i:i + n] for n in ns for i in range(len(t) - n + 1))


def cents(gs, ys, diff):
    """指す状態ごとの真ん中。diff なら、全部の真ん中の平均を引く。"""
    cen, _ = P.centers(gs, ys)
    if not diff or not cen:
        return cen
    keys = set().union(*cen.values())
    mean = {k: sum(c.get(k, 0.0) for c in cen.values()) / len(cen) for k in keys}
    return {y: {k: c.get(k, 0.0) - mean[k] for k in keys} for y, c in cen.items()}


def lean_of(cen, g):
    cs = {c: K.cos(g, v) for c, v in cen.items()}
    m = sum(cs.values()) / len(cs) if cs else 0.0
    return {c: x - m for c, x in cs.items()}


def cue_views(qs, aux, cue_train, cue_rows=None):
    """見方ごとに、問い掛けの読み取りを問いごとに採点する。→ 見方 → 学びの中（題材を抜く）、表の問いごとの当たり、混ぜ方ごとの当たり。"""
    sel = [q for q in qs if q["条件"] != O.CONTROL]
    true = [y for _, _, y in cue_train]
    topics = sorted({d for d, _, _ in cue_train})
    human = lambda i, row: human_line(row)
    sts = {q["問"]: {k: cand_states(q, aux, k, human) for k in ("A", "B")} for q in sel}
    out = {}
    drawn = P.mixes(true, N_MIX)
    for name, ns, diff in VIEWS:
        gs = [grams_n(t, ns) for _, t, _ in cue_train]
        cue_g = {}
        for q in sel:
            lines = q["履歴"][-LAST:] if cue_rows is None else [q["履歴"][j] for j in cue_rows if -len(q["履歴"]) <= j < 0]
            cue_g[q["問"]] = grams_n("".join((ln.get("文", "") or "") for ln in lines), ns)

        def loo(ys):
            hit, by = 0, {}
            for d in topics:
                a = [i for i, x in enumerate(cue_train) if x[0] != d]
                cen = cents([gs[i] for i in a], [ys[i] for i in a], diff)
                for i, x in enumerate(cue_train):
                    if x[0] != d:
                        continue
                    w = lean_of(cen, gs[i])
                    y = max(sorted(w), key=lambda c: w[c]) if w else None
                    hit += y == true[i]
                    e = by.setdefault(true[i], [0, 0])
                    e[0] += y == true[i]
                    e[1] += 1
            return hit, {k: f"{a}/{b}" for k, (a, b) in sorted(by.items())}

        def table(ys):
            cen = cents(gs, ys, diff)
            hits, top = {}, Counter()
            for q in sel:
                w = lean_of(cen, cue_g[q["問"]])
                top[max(sorted(w), key=lambda c: w[c])] += 1
                sc = {k: sum(x for c, x in w.items() if set(FIT.get(c, ())) & sts[q["問"]][k]) for k in ("A", "B")}
                hits[q["問"]] = 0.5 if sc["A"] == sc["B"] else float(("A" if sc["A"] > sc["B"] else "B") == q["正解"])
            return hits, dict(top)

        h, by = loo(true)
        hits, top = table(true)
        out[name] = dict(学びの中_題材を抜く=dict(当たり=h, 行=len(cue_train), 状態ごと=by, 混ぜ方ごとの当たり=[loo(d[0])[0] for d in drawn]),
                         表=dict(問の数=len(sel), 当たり=sum(v == 1.0 for v in hits.values()), 同点=sum(v == 0.5 for v in hits.values()), 問ごと=hits, 向きが一番大きい状態=top,
                                混ぜ方ごとの当たり=[sum(v == 1.0 for v in table(d[0])[0].values()) for d in drawn]))
    return out


def cue_explain(qs, cue_train, cue_rows=None, ns=(2,), top=6, near=3):
    """読み取りの中身を見る（採点はしない）。問いごとに、問い掛けの文、状態ごとの近さ、近い学びの文、近さを作っている文字の組。"""
    gs = [grams_n(t, ns) for _, t, _ in cue_train]
    cen = cents(gs, [y for _, _, y in cue_train], False)
    out = {}
    for q in qs:
        if q["条件"] == O.CONTROL:
            continue
        lines = q["履歴"][-LAST:] if cue_rows is None else [q["履歴"][j] for j in cue_rows if -len(q["履歴"]) <= j < 0]
        text = "".join((ln.get("文", "") or "") for ln in lines)
        g = grams_n(text, ns)
        cs = {c: K.cos(g, v) for c, v in cen.items()}
        order = sorted(cs, key=lambda c: (-cs[c], c))
        nb = sorted(((K.cos(g, gs[i]), i) for i in range(len(gs))), key=lambda x: (-x[0], x[1]))[:near]
        pull = {c: [k for k, _ in sorted(((k, g[k] * cen[c].get(k, 0.0)) for k in g if cen[c].get(k, 0.0) > 0), key=lambda x: (-x[1], x[0]))[:top]] for c in order[:2]}
        out[q["問"]] = dict(問い掛けの文=text, 読み=order[0] if order else None, 状態ごとの近さ={c: round(cs[c], 4) for c in order},
                           近い学びの文=[dict(題材=cue_train[i][0], 文=cue_train[i][1], 指す状態=cue_train[i][2], 近さ=round(x, 4)) for x, i in nb], 近さを作る組=pull)
    return out


# 題材の重なりで重みを付ける（run113。run112 で、1 つの題材の 1 文だけが持つ語に読みが引かれていたため）。
# 同じ状態の例の内、いくつの題材にその文字の組が出るかだけで決める。辞書や決まりは足さない。
WEIGHS = (("そのまま", None), ("題材の重なり・なだらか", "soft"), ("題材の重なり・2 つ以上", "hard"))


def cents_topic(gs, ys, ds, mode):
    """指す状態ごとの真ん中。mode が有れば、その状態の例で 1 つの題材にしか出ない組を消す（hard）か、出る題材の数に合わせて弱める（soft: (t-1)/(T-1)）。"""
    cen, _ = P.centers(gs, ys)
    if mode is None:
        return cen
    seen, tops = {}, {}
    for g, y, d in zip(gs, ys, ds):
        tops.setdefault(y, set()).add(d)
        for k in g:
            seen.setdefault((y, k), set()).add(d)
    out = {}
    for y, c in cen.items():
        T = len(tops[y])
        out[y] = {}
        for k, v in c.items():
            t = len(seen[(y, k)])
            w = 1.0 if T < 2 else ((t - 1) / (T - 1) if mode == "soft" else float(t >= 2))
            if w > 0:
                out[y][k] = v * w
    return out


def _read(cen, g):
    cs = {c: K.cos(g, v) for c, v in cen.items()}
    order = sorted(cs, key=lambda c: (-cs[c], c))
    return order, cs


def cue_topic(qs, cue_train, cue_rows=None, ns=(2,)):
    """重みの付け方ごとに、学びの中（題材を抜く）の当たりと、表の問い掛けの文の種類ごとの読みを出す。表の採点はしない（指す状態の欄が無いので、読みを返すだけ）。"""
    ds = [d for d, _, _ in cue_train]
    true = [y for _, _, y in cue_train]
    gs = [grams_n(t, ns) for _, t, _ in cue_train]
    topics = sorted(set(ds))
    drawn = P.mixes(true, N_MIX)
    kinds = {}
    for q in qs:
        if q["条件"] == O.CONTROL:
            continue
        lines = q["履歴"][-LAST:] if cue_rows is None else [q["履歴"][j] for j in cue_rows if -len(q["履歴"]) <= j < 0]
        kinds.setdefault("".join((ln.get("文", "") or "") for ln in lines), []).append(q["問"])
    out = {}
    for name, mode in WEIGHS:
        def loo(ys):
            hit, by, emp = 0, {}, 0
            for d in topics:
                a = [i for i in range(len(ds)) if ds[i] != d]
                cen = cents_topic([gs[i] for i in a], [ys[i] for i in a], [ds[i] for i in a], mode)
                for i in range(len(ds)):
                    if ds[i] != d:
                        continue
                    order, cs = _read(cen, gs[i])
                    emp += not any(cs.values())
                    ok = bool(order) and any(cs.values()) and order[0] == true[i]
                    hit += ok
                    e = by.setdefault(true[i], [0, 0])
                    e[0] += ok
                    e[1] += 1
            return hit, {k: f"{a}/{b}" for k, (a, b) in sorted(by.items())}, emp

        h, by, emp = loo(true)
        cen = cents_topic(gs, true, ds, mode)
        table = {}
        for text, ids in kinds.items():
            order, cs = _read(cen, grams_n(text, ns))
            table[text] = dict(問=ids, 読み=order[0] if order and any(cs.values()) else None, 状態ごとの近さ={c: round(cs[c], 4) for c in order})
        out[name] = dict(学びの中_題材を抜く=dict(当たり=h, 行=len(ds), 状態ごと=by, どの状態にも重ならない行=emp, 混ぜ方ごとの当たり=[loo(d[0])[0] for d in drawn]),
                         残った組の数={y: len(c) for y, c in sorted(cen.items())}, 表の問い掛けの種類ごと=table)
    return out


# 言い換えの版（run114。研究担当の q15。評価の問い掛けを別の言い方に差し替え、学びの例を足す前と後で比べる）。
def read_variants(path):
    """言い換えの表（元の問いの出だし / 版 / 差替文 / 指す状態）→ [(出だし, 版, 文, 指す状態)]。指す状態と版は採点にだけ使う。"""
    with open(path, encoding="utf-8", newline="") as f:
        return [((r.get("元の問いの出だし") or "").strip(), (r.get("版") or "").strip(), (r.get("差替文") or "").strip(), (r.get("指す状態") or "").strip()) for r in csv.DictReader(f, delimiter="\t")]


def apply_variant(qs, variants, ver, open_mark="「", close_mark="」"):
    """採点用の問いの、問い掛けの行（最後の LAST 行の内、「出だし で始まる行）を、その版の文に差し替えた問いの並びを返す。元は変えない。
    当てはまる行が 1 つでない問いが有れば止める。対照の問いはそのまま。"""
    mine = [(h, t) for h, v, t, _ in variants if v == ver]
    out = []
    for q in qs:
        if q["条件"] == O.CONTROL:
            out.append(q)
            continue
        hist = [dict(ln) for ln in q["履歴"]]
        hits = [(j, t) for j in range(max(0, len(hist) - LAST), len(hist)) for h, t in mine if (hist[j].get("文", "") or "").startswith(open_mark + h)]
        if len(hits) != 1:
            raise ValueError(f"問 {q['問']}: 版 {ver} の出だしに当てはまる行が {len(hits)} 個")
        j, t = hits[0]
        old = hist[j]["文"]
        k = old.find(close_mark)
        hist[j]["文"] = open_mark + t + (old[k:] if k >= 0 else close_mark)
        out.append({**q, "履歴": hist})
    return out


def variants_read(variants, trains, ns=(2,), near=2):
    """言い換えの文そのものを読む（表は使わない）。trains: 名前 → 問い掛けの例。→ 学びの例ごとの、当たり（版ごと、状態ごと）、混ぜ方ごとの当たり、文ごとの読み。"""
    out = {}
    for name, tr in trains.items():
        gs = [grams_n(t, ns) for _, t, _ in tr]
        true = [y for _, _, y in tr]

        def run(ys, detail=False):
            cen = cents(gs, ys, False)
            hit, by_v, by_s, rows = 0, {}, {}, []
            for h, v, t, want in variants:
                g = grams_n(t, ns)
                order, cs = _read(cen, g)
                got = order[0] if order and any(cs.values()) else None
                ok = got == want
                hit += ok
                for d, key in ((by_v, v), (by_s, want)):
                    e = d.setdefault(key, [0, 0])
                    e[0] += ok
                    e[1] += 1
                if detail:
                    nb = sorted(((K.cos(g, gs[i]), i) for i in range(len(gs))), key=lambda x: (-x[0], x[1]))[:near]
                    rows.append(dict(出だし=h, 版=v, 文=t, 指す状態=want, 読み=got, 状態ごとの近さ={c: round(cs[c], 4) for c in order},
                                     近い学びの文=[dict(文=tr[i][1], 指す状態=tr[i][2], 近さ=round(x, 4)) for x, i in nb]))
            fmt = lambda d: {k: f"{a}/{b}" for k, (a, b) in sorted(d.items())}
            return hit, fmt(by_v), fmt(by_s), rows

        h, bv, bs, rows = run(true, True)
        out[name] = dict(学びの文の数=len(tr), 言い換えの数=len(variants), 当たり=h, 版ごと=bv, 状態ごと=bs, 混ぜ方ごとの当たり=[run(d[0])[0] for d in P.mixes(true, N_MIX)], 文ごと=rows)
    return out


def variants_pairs(qs, aux, variants, state_train, trains, cue_rows=None):
    """版ごとに問い掛けを差し替えた表で、比べ 2（人の状態を渡す形）を数える。→ 学びの例 → 版 → 両方当たり・問いごとの当たり・混ぜ方ごと。「元」は差し替え無し。
    同じ履歴の使い回しなので、版をまたいで足した数を独り立ちした数とは読まない。"""
    vers = sorted({v for _, v, _, _ in variants})
    out = {}
    for name, tr in trains.items():
        out[name] = {}
        for ver in ["元"] + vers:
            r = measure(qs if ver == "元" else apply_variant(qs, variants, ver), aux, state_train, tr, cue_rows)
            x = r["本番"]["採点用"][HUMAN]
            out[name][ver] = dict(問の数=x["問の数"], 問いごとの当たり=x["当たり"], 両方当たり=x["両方当たり"], 対ごと=x["対ごと"], 向きが一番大きい状態=r["本番"]["採点用"]["問い掛けの向きが一番大きい状態"],
                                  混ぜ方ごとの両方当たり=r["確かめの世界_混ぜ方ごとの両方当たり"][HUMAN])
    return out


def repeat_sets(add):
    """足した例を、同じ文の数で「同じ言い方の繰り返し」と「言い方を増やす」に分ける（run115）。
    言い方の番号は、同じ（題材, 指す状態）の中で出て来た順。題材は出て来た順に前半・後半。
    → 名前 → 例。言い方 k つ目 × 全題材（言い方 1 つを全題材で繰り返す）と、全部の言い方 × 題材の半分（言い方は多く、繰り返しは半分）。"""
    seen, rank, topics = Counter(), [], []
    for d, _, y in add:
        rank.append(seen[(d, y)])
        seen[(d, y)] += 1
        if d not in topics:
            topics.append(d)
    half = len(topics) // 2
    out = {}
    for k in sorted(set(rank)):
        out[f"言い方 {k + 1} つ目 × 全題材"] = [x for x, r in zip(add, rank) if r == k]
    out["全部の言い方 × 題材の前半"] = [x for x in add if x[0] in topics[:half]]
    out["全部の言い方 × 題材の後半"] = [x for x in add if x[0] in topics[half:]]
    return out


def neutral_keep(state_train, neutral, mixed=False):
    """状態を変えない文（相づち、道具に触れるだけの文。研究担当の Q14 (3)）を、文から状態を読む段が「何も無い」と読めるか（run131）。
    「何も無い」と読めば、覚えている状態はそのまま残る。別の状態と読めば、覚えている状態を上書きしてしまう。
    題材を 1 つずつ抜く。学びは 2 通り: 元の例だけ / 元の例に、他の題材の「状態を変えない文」を足した物。mixed=True なら学びの印を混ぜる（確かめの世界）。
    → 当て方ごとに、学びごとの dict(行, 残った, 行ごと=[読んだ状態])。行ごとの並びは neutral の順（文は出さない）。"""
    out = {}
    g_old, y_old = [K.grams(t) for _, t, _ in state_train], [y for _, _, y in state_train]
    g_new, y_new = [K.grams(t) for _, t, _ in neutral], [y for _, _, y in neutral]
    if mixed:
        y_old, y_new = P.mix(y_old), P.mix(y_new)
    for method in P.METHODS[1:]:
        res = {}
        for name, use_new in (("元の例だけ", False), ("状態を変えない文を足す", True)):
            read = []
            for i, (d, _, _) in enumerate(neutral):
                tg = [g for g, x in zip(g_old, state_train) if x[0] != d] + ([g for g, x in zip(g_new, neutral) if x[0] != d] if use_new else [])
                ty = [y for y, x in zip(y_old, state_train) if x[0] != d] + ([y for y, x in zip(y_new, neutral) if x[0] != d] if use_new else [])
                read.append(P.guess_near(tg, ty, g_new[i]) if method == P.METHODS[1] else P.guess_center(P.centers(tg, ty), g_new[i]))
            res[name] = dict(行=len(read), 残った=sum(y == NOTHING for y in read), 行ごと=read)
        out[method] = res
    return out


def neutral_control(state_train, neutral):
    """run131 の比べ役の作り直し（run135）。「状態を変えない文を足すと残る」のは、その文の言い方を学んだからか、「何も無い」の例が増えただけか。
    足す文を、同じ数の、長さの近い、状態の有る別の文に替える: 学びの元の例（他の題材）の内、状態の有る行を、足すはずだった文と長さが一番近い順に 1 つずつ選び、印だけ「何も無い」に付け替える
    （行は増やさない。同じ文が 2 つの印で並ぶのを避けるため）。「何も無い」の例の数は run131 の「足す」と同じに成るが、言い方は相づちではない。
    → 当て方ごとに dict(行, 残った, 付け替えた数の平均, 行ごと)。乱数は使わない（長さが同じなら、表の先の行）。"""
    out = {}
    g_old = [K.grams(t) for _, t, _ in state_train]
    g_new = [K.grams(t) for _, t, _ in neutral]
    for method in P.METHODS[1:]:
        read, moved = [], []
        for i, (d, _, _) in enumerate(neutral):
            idx = [j for j, x in enumerate(state_train) if x[0] != d]
            ys = {j: state_train[j][2] for j in idx}
            pool = [j for j in idx if ys[j] != NOTHING]
            n = 0
            for dd, t, _ in neutral:
                if dd == d or not pool:
                    continue
                j = min(pool, key=lambda k: (abs(len(state_train[k][1]) - len(t)), k))
                pool.remove(j)
                ys[j] = NOTHING
                n += 1
            tg, ty = [g_old[j] for j in idx], [ys[j] for j in idx]
            read.append(P.guess_near(tg, ty, g_new[i]) if method == P.METHODS[1] else P.guess_center(P.centers(tg, ty), g_new[i]))
            moved.append(n)
        out[method] = dict(行=len(read), 残った=sum(y == NOTHING for y in read), 付け替えた数の平均=round(sum(moved) / max(len(moved), 1), 2), 行ごと=read)
    return out


def neutral_compare(state_train, neutral_sets, state_eval):
    """状態を変えない文を学びに足す時、言い方の違う 2 組で比べる（run136。研究担当の組み方 = 掲示板 #66）。
    neutral_sets: {名前: [(題材, 文, 「何も無い」)]}（例: 相づち・道具の文 / 雑談）。state_eval: 学びに入れない、状態の有る言い換え [(題材, 文, 状態)]。
    題材を 1 つずつ抜く。学びの状態の例（他の題材の state_train）は、どの条件でも同じ。条件 = 元の例だけ / 元の例 + 組 1 つ（他の題材の分）。
    どの条件にも、抜いた題材の、全部の組の文と、状態の有る言い換えを同じ様に出す。
    → 当て方ごと・条件ごとに dict(足した数の平均, 状態を変えない文={組: dict(行, 保った, 行ごと)}, 状態の有る文=dict(行, 当たり, 保ってしまった, 取り違えた, 行ごと))。
    保った = 「何も無い」と読んだ（覚えた状態が残る）。保ってしまった = 状態の有る文を「何も無い」と読んだ。取り違えた = 別の状態と読んだ。文は出さない。"""
    out = {}
    g_old = [K.grams(t) for _, t, _ in state_train]
    g_set = {nm: [K.grams(t) for _, t, _ in rows] for nm, rows in neutral_sets.items()}
    g_ev = [K.grams(t) for _, t, _ in state_eval]
    topics = sorted({x[0] for rows in neutral_sets.values() for x in rows} | {x[0] for x in state_eval})
    conds = [("元の例だけ", None)] + [(f"{nm}を足す", nm) for nm in neutral_sets]
    for method in P.METHODS[1:]:
        res = {}
        for cname, use in conds:
            neu = {nm: [None] * len(rows) for nm, rows in neutral_sets.items()}
            ev, added = [None] * len(state_eval), []
            for d in topics:
                tg = [g for g, x in zip(g_old, state_train) if x[0] != d]
                ty = [x[2] for x in state_train if x[0] != d]
                if use is not None:
                    tg = tg + [g for g, x in zip(g_set[use], neutral_sets[use]) if x[0] != d]
                    ty = ty + [x[2] for x in neutral_sets[use] if x[0] != d]
                added.append(len(ty) - sum(x[0] != d for x in state_train))
                cen = None if method == P.METHODS[1] else P.centers(tg, ty)
                read = (lambda g: P.guess_near(tg, ty, g)) if cen is None else (lambda g: P.guess_center(cen, g))
                for nm, rows in neutral_sets.items():
                    for i, x in enumerate(rows):
                        if x[0] == d:
                            neu[nm][i] = read(g_set[nm][i])
                for i, x in enumerate(state_eval):
                    if x[0] == d:
                        ev[i] = read(g_ev[i])
            gold = [x[2] for x in state_eval]
            res[cname] = dict(足した数の平均=round(sum(added) / max(len(added), 1), 2),
                              状態を変えない文={nm: dict(行=len(r), 保った=sum(y == NOTHING for y in r), 行ごと=r) for nm, r in neu.items()},
                              状態の有る文=dict(行=len(ev), 当たり=sum(y == t for y, t in zip(ev, gold)), 保ってしまった=sum(y == NOTHING for y in ev),
                                           取り違えた=sum(y != t and y != NOTHING for y, t in zip(ev, gold)), 行ごと=ev))
        out[method] = res
    return out


def paraphrase_gain(state_train, add_train, evals):
    """状態の有る文の言い換えを学びに足すと、別の言い換え（評価用。学びには入れない）が読める様に成るか（run142。研究担当の組み方 = 掲示板 #74）。
    学びは 2 通り: 元の例だけ / 元の例 + 足す例。切り方も 2 通り: 全部の題材で学ぶ（既に知っている題材の言い換え）/ 評価の文の題材を学びから抜く。
    → dict(行ごと=[評価の文ごとに 正解・文の長さ・切り方ごとの読みと、学びの文との一番大きい文字の重なり], まとめ={切り方: {当て方: {学び: 状態ごとの当たり と 動き}}})。文は出さない。"""
    g_old, g_add, g_ev = ([K.grams(t) for _, t, _ in rows] for rows in (state_train, add_train, evals))
    states = sorted({y for _, _, y in evals})
    rows = [dict(題材の番号=None, 正解=y, 文の長さ=len(t), 読み={}, 一番大きい重なり={}) for _, t, y in evals]
    topics = sorted({d for d, _, _ in evals})
    summary = {}
    for cut in ("全部の題材で学ぶ", "評価の文の題材を抜く"):
        summary[cut] = {}
        for i, (d, _, y) in enumerate(evals):
            rows[i]["題材の番号"] = topics.index(d)
            for name, use_add in (("元の例だけ", False), ("言い換えを足す", True)):
                keep = lambda x: cut == "全部の題材で学ぶ" or x[0] != d
                tg = [g for g, x in zip(g_old, state_train) if keep(x)] + ([g for g, x in zip(g_add, add_train) if keep(x)] if use_add else [])
                ty = [x[2] for x in state_train if keep(x)] + ([x[2] for x in add_train if keep(x)] if use_add else [])
                sims = [K.cos(g_ev[i], g) for g in tg]
                j = max(range(len(sims)), key=lambda k: (sims[k], -k)) if sims else None
                rows[i]["一番大きい重なり"][f"{cut}・{name}"] = dict(近さ=round(float(sims[j]), 3), その行の状態=ty[j], 同じ状態の行との一番大きい近さ=round(float(max([c for c, t in zip(sims, ty) if t == y], default=0.0)), 3)) if j is not None else None
                for method in P.METHODS[1:]:
                    got = P.guess_near(tg, ty, g_ev[i]) if method == P.METHODS[1] else P.guess_center(P.centers(tg, ty), g_ev[i])
                    rows[i]["読み"][f"{cut}・{method}・{name}"] = got
        for method in P.METHODS[1:]:
            m = {}
            for name in ("元の例だけ", "言い換えを足す"):
                got = [r["読み"][f"{cut}・{method}・{name}"] for r in rows]
                m[name] = dict(行=len(rows), 当たり=sum(g == r["正解"] for g, r in zip(got, rows)), 何も無いと読んだ=sum(g == NOTHING for g in got),
                               状態ごとの当たり={st: f"{sum(g == st for g, r in zip(got, rows) if r['正解'] == st)} / {sum(r['正解'] == st for r in rows)}" for st in states})
            b, a = ([r["読み"][f"{cut}・{method}・{n}"] for r in rows] for n in ("元の例だけ", "言い換えを足す"))
            m["動き"] = {st: dict(読めなかったが読めた=sum(x != st and y == st for x, y, r in zip(b, a, rows) if r["正解"] == st), 読めていたが外れた=sum(x == st and y != st for x, y, r in zip(b, a, rows) if r["正解"] == st)) for st in states}
            summary[cut][method] = m
    return dict(行ごと=rows, まとめ=summary)


def neutral_cost(state_train, neutral):
    """状態を変えない文を学びに足すと、元の例の読み取りがどう変わるか（題材を 1 つ抜く。元の例の行だけを採点）。
    → 当て方ごとに dict(足す前, 足した後)。それぞれ 行・当たり・「何も無い」と読み違えた行（状態の有る文を、何も無いと読んだ数）。"""
    out = {}
    for name, tr in (("足す前", state_train), ("足した後", state_train + neutral)):
        gs, ys = [K.grams(t) for _, t, _ in tr], [y for _, _, y in tr]
        for method in P.METHODS[1:]:
            st = dict(行=0, 当たり=0, 何も無いと読み違えた=0)
            for i in range(len(state_train)):
                d = tr[i][0]
                a = [j for j, x in enumerate(tr) if x[0] != d]
                y = P.guess_near([gs[j] for j in a], [ys[j] for j in a], gs[i]) if method == P.METHODS[1] else P.guess_center(P.centers([gs[j] for j in a], [ys[j] for j in a]), gs[i])
                st["行"] += 1
                st["当たり"] += y == ys[i]
                st["何も無いと読み違えた"] += y == NOTHING and ys[i] != NOTHING
            out.setdefault(method, {})[name] = st
    return out
