"""I49zzzo: 履歴だけが違う対で、直近だけの読み方と、履歴を持つ読み方を比べる（研究担当の案。未確定の試し。数えだけ）。

研究担当（掲示板の gpt、話題 2 の #19・#22）の表 v3: 対の 2 問は、最後の数行と候補 A・B が文もラベルも全く同じで、
前の履歴だけが違い、正解が入れ替わる。最後の行だけを見る読み方は、対の両方には当たれない（同じ答えを 2 回出すから）。
補助表（問・役・行をキーに、言及場所、現在地、移動の状態、移動先、作業ID、作業の状態、対ID）が付く。

比べる物:
  ラベルの読み方    I49zzzj の全部（主表の 4 つの席だけを見る）
  文の読み方        I49zzzk の全部（文字の重なり）
  状態の表          補助表の観測（作業ID と作業の状態、移動の状態と移動先）を履歴の順に読んで、作業ごと・場所ごとの今の状態を持つ。
                    候補の点 = 候補の作業の今の状態の点（中断 2、進行中 1、完了 0、見ていない 0.5）
                             ＋ 候補の場所に「到着」した事が有れば 1、予定・提案だけなら 0（場所が「-」の候補は足さない）。
                    人が付けた観測をそのまま入力にするので、文を読む力は測っていない（持ち方の上限を見る比べ役）。
                    対ID・問の番号・正解・条件は使わない。
採点: 問ごとの当たりと、対の両方に当たった対の数。観測が全部同じ対照の対（条件「観測同一対照」）は別に出す。
      対照では、決まった選び方なら 6 問で 3 問、両方当たりは 0 になるはず。

手で置いた物: 状態の点（中断 2、進行中 1、完了 0、見ていない 0.5）、到着の点 1、作業と場所を足す事。
"""
from __future__ import annotations

import i49zzzj_scene as S
import i49zzzk_text_scene as K

STATE = {"中断": 2.0, "進行中": 1.0, "完了": 0.0}
UNSEEN = 0.5
CONTROL = "観測同一対照"
TABLE = "状態の表"


def table_score(aux, qid, n_hist, cand_role, cand_place, pred=None):
    """補助表の観測から、候補 1 つの点を出す。pred = {(問, 行): {欄: 値}} が有れば、履歴の行のその欄だけを差し替える（I49zzzp）。"""
    task, arrived = {}, set()
    for i in range(1, n_hist + 1):
        row = aux.get((qid, "履歴", i), {})
        if pred is not None:
            row = {**row, **pred.get((qid, i), {})}
        t, st = row.get("作業ID", S.NONE), row.get("作業の状態", S.NONE)
        if t not in ("", S.NONE) and st in STATE:
            task[t] = st
        if row.get("移動の状態") == "到着":
            for k in ("移動先", "現在地"):
                v = row.get(k, S.NONE)
                if v not in ("", S.NONE, "不明"):
                    arrived.add(v)
    c = aux.get((qid, cand_role, 0), {})
    t = c.get("作業ID", S.NONE)
    s = 0.0
    if t not in ("", S.NONE):
        s += STATE[task[t]] if t in task else UNSEEN
    places = {v for v in (cand_place, c.get("言及場所", S.NONE), c.get("現在地", S.NONE), c.get("移動先", S.NONE)) if v not in ("", S.NONE, "不明")}
    if places:
        s += 1.0 if places & arrived else 0.0
    return s


def measure(qs, aux, half=1.0):
    """qs: read_items の問い。aux: read_aux の補助表。→ 採点用の対と対照の対を分けた数。"""
    pairs = S.pairs_of(aux)
    out = {}
    for name, sel in (("採点用", [q for q in qs if q["条件"] != CONTROL]), ("対照", [q for q in qs if q["条件"] == CONTROL])):
        if not sel:
            continue
        detail = {}
        lab = S.measure(sel, half=half, probe=0, detail=detail)
        txt = K.measure(sel, half=half, detail=detail)
        conds = sorted({q["条件"] for q in sel})
        hit = {c: [] for c in conds}
        tie = 0
        for q in sel:
            a = table_score(aux, q["問"], len(q["履歴"]), "候補A", q["候補"]["A"]["場所"])
            b = table_score(aux, q["問"], len(q["履歴"]), "候補B", q["候補"]["B"]["場所"])
            h = 0.5 if a == b else float(("A" if a > b else "B") == q["正解"])
            tie += a == b
            hit[q["条件"]].append(h)
            detail.setdefault(TABLE, {})[q["問"]] = h
        ids = {q["問"] for q in sel}
        ps = S.pair_score(detail, {p: v for p, v in pairs.items() if set(v) <= ids})
        res = {}
        for n in detail:
            src = lab["読み方"].get(n) or txt["読み方"].get(n)
            if n == TABLE:
                allq = [x for c in conds for x in hit[c]]
                src = dict(当たり=round(sum(allq) / len(allq), 4), 同点=int(tie), 条件ごと={c: round(sum(hit[c]) / len(hit[c]), 4) for c in conds})
            res[n] = dict(当たり=src["当たり"], 同点=src["同点"], 条件ごと=src["条件ごと"], **ps[n])
        out[name] = dict(問の数=len(sel), 条件=conds, 読み方=res)
    return out
