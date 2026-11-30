"""I49zzzq: 問い掛けがどの状態を指しているかを、状態の言い方との近さで読む（未確定の試し。数えだけ）。

run102（97 節）で、人が付けた状態を持つ表も、合図を替えた対では 0 対だった。「止めた方を選ぶ」という決まった選び方しか無いため。
ここでは 1 つだけ替える: 選び方を、問い掛けの文から決める。状態そのものは、人が付けた観測のまま（I49zzzo の表と同じ読み方）。
なので、当たっても「文から席が読めた」とは言えない。言えるのは「問い掛けがどの状態を指すかは、状態の言い方との近さで拾える」まで。

作り:
  問い掛け     履歴の最後の 2 行の文をつなげた物（どの行が問い掛けかは教えない）。
  状態の言い方 別の題材の学び用の例（研究担当の q12_state_train.tsv。完了・中断・到着・言及のみ）を、状態ごとに文字 2 つ組で足して行の数で割った物。
  向き         状態 s ごとに、問い掛けと s の言い方の重なり（cos）。4 つの平均を引く。
  候補の状態   補助表の観測を履歴の順に読む。候補の作業の今の状態（完了・中断。進行中や見ていない物は無し）と、
               候補の場所（到着した事が有れば 到着、話に出ただけなら 言及のみ）。
  候補の点     候補の状態それぞれの向きを足す。状態の無い候補は 0。
比べ役: 状態の表（I49zzzo。決まった選び方）。
確かめの世界: 学び用の例の印を黄金比で混ぜる（P.mix。run104 は rotate で、状態の名前の付け替えにしかなっていなかった。run106 で直した）。

見込みと弱み: 「終わった方」と「まだ終わっていない方」は文字の並びが似ているので、打ち消しの有る問い掛けは読めないはず。

手で置いた物: 文字 2 つ組、最後の 2 行、平均を引く事、進行中の候補を 0 にする事、作業と場所の向きを足す事。

つないだ形（run105。状態の印を使わない）:
  履歴の行（問い掛けの 2 行を除く）ごとに、文の「向き」（状態ごと。上と同じ作り）を出す。
  候補の状態の束 = 行ごとの向き × その行と候補の結び付き、の足し（新しい行ほど重く。半減期は行の数で、無しも比べる）。
  候補の点 = 問い掛けの向き と 候補の状態の束 の、状態ごとの掛け算の足し。
  結び付きは 2 通り: 「文の重なり」（行の文と候補の文の文字 2 つ組の cos。人の印は何も使わない）と、
                    「人の印」（補助表の作業ID か場所が候補と同じ行だけ 1。どこで落ちるかを見るための比べ役）。
  「何も無い」行は、向きが 4 つとも平らに近ければ自然に効かなくなる、という見込み（確かめていない）。
  確かめの世界は 2 つ: 印の「名前の付け替え」（rotate。この形は状態の名前に左右されない作りなので、本番と同じ数になるはず）と、
  印を「混ぜる」（P.mix。状態ごとの言い方が混ざって、向きが意味を持たなくなる）。
  比べ役「じかの重なり」: 状態の言い方を通さず、問い掛けの文と履歴の行の文の重なり（cos）をそのまま使う（結び付きは文の重なり）。
  問い掛けと履歴の行が同じ語を使っていれば、状態の言い方を知らなくても当たる。つないだ形がこれを超えなければ、状態の言い方は効いていない。
  手で置いた物（足し）: 問い掛けの 2 行を履歴から除く事、半減期 2 行。
"""
from __future__ import annotations

import i49zzzj_scene as S
import i49zzzk_text_scene as K
import i49zzzo_pairs as O
import i49zzzp_state_text as P

CUE = "問い掛けから選ぶ"
LAST = 2
SKIP = ("", S.NONE, "不明")


def cand_states(aux, qid, n_hist, cand_role, cand_place):
    """補助表の観測 → 候補の状態の list（完了・中断・到着・言及のみ の内、当たる物）。"""
    task, arrived, said = {}, set(), set()
    for i in range(1, n_hist + 1):
        row = aux.get((qid, "履歴", i), {})
        t, st = row.get("作業ID", S.NONE), row.get("作業の状態", S.NONE)
        if t not in SKIP and st in O.STATE:
            task[t] = st
        mv = row.get("移動の状態", "")
        for k in ("移動先", "現在地") if mv == P.ARRIVE else ("移動先", "言及場所"):
            v = row.get(k, S.NONE)
            if v not in SKIP:
                (arrived if mv == P.ARRIVE else said).add(v)
    c = aux.get((qid, cand_role, 0), {})
    out = []
    t = c.get("作業ID", S.NONE)
    if task.get(t) in ("完了", "中断"):
        out.append(task[t])
    places = {v for v in (cand_place, c.get("言及場所", S.NONE), c.get("現在地", S.NONE), c.get("移動先", S.NONE)) if v not in SKIP}
    if places & arrived:
        out.append(P.ARRIVE)
    elif places & said:
        out.append("言及のみ")
    return out


def lean(cen, text):
    """問い掛けの文 → {状態: 向き}（平均を引いた重なり）。"""
    g = K.grams(text)
    c = {s: K.cos(g, v) for s, v in cen.items()}
    m = sum(c.values()) / len(c) if c else 0.0
    return {s: x - m for s, x in c.items()}


def measure(qs, aux, train):
    """→ 本番と確かめの世界で、採点用と対照の、問い掛けから選ぶ形と状態の表の数。"""
    pairs = S.pairs_of(aux)
    tr_g = [K.grams(t) for _, t, _ in train]
    tr_y = [y for _, _, y in train]
    out = {}
    for world, ys in (("本番", tr_y), ("確かめの世界", P.mix(tr_y))):
        cen, _ = P.centers(tr_g, ys)
        res = {}
        for name, sel in (("採点用", [q for q in qs if q["条件"] != O.CONTROL]), ("対照", [q for q in qs if q["条件"] == O.CONTROL])):
            if not sel:
                continue
            detail = {O.TABLE: {}, CUE: {}}
            tie = {O.TABLE: 0, CUE: 0}
            nostate = 0
            for q in sel:
                n = len(q["履歴"])
                w = lean(cen, "".join((ln.get("文", "") or "") for ln in q["履歴"][-LAST:]))
                sc = {}
                for r, k in (("候補A", "A"), ("候補B", "B")):
                    sts = cand_states(aux, q["問"], n, r, q["候補"][k]["場所"])
                    nostate += not sts
                    sc[k] = (O.table_score(aux, q["問"], n, r, q["候補"][k]["場所"]), sum(w.get(s, 0.0) for s in sts))
                for j, nm in enumerate((O.TABLE, CUE)):
                    a, b = sc["A"][j], sc["B"][j]
                    detail[nm][q["問"]] = 0.5 if a == b else float(("A" if a > b else "B") == q["正解"])
                    tie[nm] += a == b
            ids = {q["問"] for q in sel}
            ps = S.pair_score(detail, {p: v for p, v in pairs.items() if set(v) <= ids})
            res[name] = {nm: dict(問の数=len(sel), 当たり=round(sum(detail[nm].values()) / len(sel), 4), 同点=int(tie[nm]), **ps[nm]) for nm in detail}
            res[name]["状態の無い候補"] = int(nostate)
        out[world] = res
    return out


CHAIN_TEXT = "つなぐ・文の重なり"
CHAIN_HUMAN = "つなぐ・人の印の結び付き"
CHAIN_DIRECT = "じかの重なり（状態の言い方を通さない）"
HALVES = (None, 2.0)


def _link_human(aux, qid, i, cand_role, cand_place):
    row, c = aux.get((qid, "履歴", i), {}), aux.get((qid, cand_role, 0), {})
    t = c.get("作業ID", S.NONE)
    if t not in SKIP and row.get("作業ID", S.NONE) == t:
        return 1.0
    places = {v for v in (cand_place, c.get("言及場所", S.NONE), c.get("現在地", S.NONE), c.get("移動先", S.NONE)) if v not in SKIP}
    here = {v for v in (row.get("言及場所", S.NONE), row.get("現在地", S.NONE), row.get("移動先", S.NONE)) if v not in SKIP}
    return 1.0 if places & here else 0.0


def chain_score(cen, q, aux, cand_key, how, half):
    """候補 1 つの点（つないだ形）。how は CHAIN_TEXT か CHAIN_HUMAN。"""
    hist = q["履歴"]
    n = len(hist)
    cue_text = "".join((ln.get("文", "") or "") for ln in hist[-LAST:])
    w_cue = lean(cen, cue_text)
    cue_g = K.grams(cue_text)
    direct = 0.0
    cand = q["候補"][cand_key]
    cg = K.grams(cand.get("文", "") or "")
    bundle = {s: 0.0 for s in cen}
    body = n - LAST
    for i in range(1, body + 1):
        text = hist[i - 1].get("文", "") or ""
        link = _link_human(aux, q["問"], i, "候補" + cand_key, cand["場所"]) if how == CHAIN_HUMAN else K.cos(K.grams(text), cg)
        if link == 0.0:
            continue
        rec = 1.0 if half is None else 0.5 ** ((body - i) / half)
        direct += rec * link * K.cos(cue_g, K.grams(text))
        for s, x in lean(cen, text).items():
            bundle[s] += rec * link * x
    return direct if how == CHAIN_DIRECT else sum(w_cue[s] * bundle[s] for s in cen)


def measure_chain(qs, aux, train):
    """→ 半減期ごと、本番と確かめの世界ごとに、つないだ形 2 つの数。"""
    pairs = S.pairs_of(aux)
    tr_g = [K.grams(t) for _, t, _ in train]
    tr_y = [y for _, _, y in train]
    out = {}
    for half in HALVES:
        hk = "半減期 無し" if half is None else f"半減期 {half:g} 行"
        out[hk] = {}
        for world, ys in (("本番", tr_y), ("確かめの世界・名前の付け替え", P.rotate(tr_y)), ("確かめの世界・混ぜる", P.mix(tr_y))):
            cen, _ = P.centers(tr_g, ys)
            res = {}
            for name, sel in (("採点用", [q for q in qs if q["条件"] != O.CONTROL]), ("対照", [q for q in qs if q["条件"] == O.CONTROL])):
                if not sel:
                    continue
                detail = {CHAIN_TEXT: {}, CHAIN_HUMAN: {}, CHAIN_DIRECT: {}}
                tie = {CHAIN_TEXT: 0, CHAIN_HUMAN: 0, CHAIN_DIRECT: 0}
                for q in sel:
                    for how in detail:
                        a, b = chain_score(cen, q, aux, "A", how, half), chain_score(cen, q, aux, "B", how, half)
                        detail[how][q["問"]] = 0.5 if a == b else float(("A" if a > b else "B") == q["正解"])
                        tie[how] += a == b
                ids = {q["問"] for q in sel}
                ps = S.pair_score(detail, {p: v for p, v in pairs.items() if set(v) <= ids})
                res[name] = {how: dict(問の数=len(sel), 当たり=round(sum(detail[how].values()) / len(sel), 4), 同点=int(tie[how]), **ps[how]) for how in detail}
            out[hk][world] = res
    return out
