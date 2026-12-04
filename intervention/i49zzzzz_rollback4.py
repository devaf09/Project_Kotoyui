"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #194 の (a)、固定点 = #195）: 開発列 Z を 138〜140 節の全部に一本で通す（142 節、作り物）。

Z = 反証された根拠の寄与を 0 にする・既読の出典は残す・現在の点差 ア（読んだ発話の重み付きの和）で判断する。ふるいは足さない（130 節の規則だけ）。
Z+K = Z に 140 節の競合の規則 2 つ（時刻は参照として渡す）を足した列。
結果の欄: 断定（訂正の解釈 / 訂正前の解釈）/ 保留（現在値 0）/ 確定を避けた（競合の印。現在値は別に記録）。
出典の入れ替えの感度比べ: 「基本」で、反証の付け先を同じ物を扱う別の用件（同じ組の P）に意図的に入れ替える（誤選択率の推定には使わない）。
130 節の reflect / undo、閾値、時刻規則は変えない。乱数は使わない。
"""
from __future__ import annotations

import copy

import i49zzzzz_pipeline as P
import i49zzzzz_reflect as F
import i49zzzzz_reread as X
import i49zzzzz_rollback as B
import i49zzzzz_rollback2 as R2
import i49zzzzz_rollback3 as R3
import i49zzzzz_task_reference as TR
import i49zzzzz_unseen176 as U

CELLS = ("訂正の解釈", "訂正前の解釈", "保留（現在値 0）", "確定を避けた（競合）")
SWAP = ("正しい出典", "入れ替え・そのまま寄与 0", "入れ替え・138 節の規則を通す")


def _setup():
    conv, later, gold, texts, follow = U.day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    base = {u["番号"]: u["語の並び"] for u in later}
    for c in conv:
        for num, _, t in c["発話"]:
            base[num] = t
    return dict(conv=conv, later=later, gold=gold, texts=texts, follow=follow, mem=mem, rec0=rec0, rec1=rec1, base=base,
                qs=[c for c in rec1 if c.endswith("_Q")], ps=[c for c in rec1 if c.endswith("_P")])


def _rows(s, world):
    reps = B.reports(world, s["rec0"], s["rec1"], s["follow"])
    rows, _ = B.select(s["rec1"], s["texts"], reps, s["mem"])
    return rows, reps


def _cells(s, recs, weights, toks, marks, ids):
    """→ (欄ごとの数, 現在の点差)。"""
    out = dict.fromkeys(CELLS, 0)
    vals = {}
    for c in ids:
        v = R3._value(recs[c], weights.get(c, {}), toks, s["mem"])
        vals[c] = v
        a = F._ans(v, F.DAY1_TASKS)
        if marks.get(c) == B.MARK_CONFLICT:
            out[CELLS[3]] += 1
        elif a in TR.HOLDS:
            out[CELLS[2]] += 1
        elif a == s["rec1"][c]["解釈"]:
            out[CELLS[0]] += 1
        else:
            out[CELLS[1]] += 1
    return out, vals


def z_start(s, world=B.WORLDS[0]):
    """Z の出発点。→ (重み, 印)。138 節の自動の選び方（規則 a・b・c）で対象を選ぶ。"""
    rows, _ = _rows(s, world)
    _, log, _ = B.revert(s["rec1"], rows, B.COMPARE[2])
    weights = {e["記録"]: {n: 0.0 for n in s["rec1"][e["記録"]]["履歴"][-1]["足した番号"]} for e in log if e["した事"] == "戻した"}
    marks = {e["記録"]: e["印"] for e in log if e["した事"] == "保留"}
    return weights, marks


def measure_worlds(s):
    out = {}
    for world in B.WORLDS:
        weights, marks = z_start(s, world)
        cells, vals = _cells(s, s["rec1"], weights, s["base"], marks, s["qs"])
        pc, _ = _cells(s, s["rec1"], weights, s["base"], marks, s["ps"])
        out[world] = dict(Z=cells, 現在の点差=vals, 正しい訂正が壊れた=s and (len(s["ps"]) - pc[CELLS[0]]), 重みを変えた記録=sorted(weights))
    return out


def measure_inputs(s):
    weights, marks = z_start(s)
    out = {}
    for kind in B.INPUTS:
        feed = s["later"] + B.new_inputs(kind, s["later"], s["rec1"])
        toks = dict(s["base"], **{u["番号"]: u["語の並び"] for u in feed})
        after, _, _ = F.reflect(s["rec1"], s["conv"], feed, s["mem"], F.DAY1_TASKS)
        cells, vals = _cells(s, after, weights, toks, marks, s["qs"])
        pc, _ = _cells(s, after, weights, toks, marks, s["ps"])
        out[kind] = dict(Z=cells, 現在の点差=vals, 足した発話=sum(len(after[c]["読んだ番号"]) - len(s["rec1"][c]["読んだ番号"]) for c in s["qs"]),
                         正しい訂正が壊れた=len(s["ps"]) - pc[CELLS[0]])
    return out


def measure_cross(s):
    weights, marks = z_start(s)
    by = {u["番号"]: u for u in s["later"]}
    out = {}
    for who in R2.WHO:
        for kind in R2.KIND:
            for vis in R2.VIS:
                new = R2.cross_inputs(who, kind, vis, s["qs"], by)
                after, _, _ = F.reflect(s["rec1"], s["conv"], s["later"] + new, s["mem"], F.DAY1_TASKS)
                took = sum(u["番号"] in after[u["返事先"]]["読んだ番号"] for u in new)
                toks = dict(s["base"], **{u["番号"]: u["語の並び"] for u in new})
                cells, _ = _cells(s, after, weights, toks, marks, s["qs"])
                pc, _ = _cells(s, after, weights, toks, marks, s["ps"])
                out[f"{who}・{kind}・{vis}"] = dict(根拠に入れた=took, 再発=took if kind == R2.KIND[0] else 0, 取り逃し=(len(new) - took) if kind == R2.KIND[1] else 0,
                                                 Z=cells, 正しい訂正が壊れた=len(s["ps"]) - pc[CELLS[0]])
    return out


def measure_conflict(s):
    out = {}
    for kind in R2.INPUTS2:
        res = {}
        for col in ("Z", "Z+K"):
            weights, marks0 = z_start(s)
            recs, seen, held, marks = copy.deepcopy(s["rec1"]), [], {}, dict(marks0)
            notes = {c: R2.CONFLICT_NONE for c in s["qs"]}
            ever = set()
            prev = {c: F._ans(R3._value(recs[c], weights.get(c, {}), s["base"], s["mem"]), F.DAY1_TASKS) for c in recs}
            toks = dict(s["base"])
            for wave in R2.waves_for(kind, s["qs"]):
                seen = seen + wave
                toks.update({u["番号"]: u["語の並び"] for u in wave})
                feed = []
                for u in s["later"] + seen:
                    cid = u["返事先"]
                    is_new = u["番号"] in {v["番号"] for v in seen} and u["番号"] not in recs[cid]["読んだ番号"]
                    if col == "Z+K" and is_new and cid in weights:
                        side = F._ans(F._diff([u["語の並び"]], s["mem"], F.DAY1_TASKS), F.DAY1_TASKS)
                        late = u.get("観察の時刻") is not None and u["観察の時刻"] > R2.T_REFUTE
                        if side == s["rec1"][cid]["解釈"] and not late:                    # K の規則 1（反証された解釈と同じ向きで、後の時刻でない）
                            if u["番号"] not in held.setdefault(cid, []):
                                held[cid].append(u["番号"])
                            continue
                    feed.append(u)
                recs, _, _ = F.reflect(recs, s["conv"], feed, s["mem"], F.DAY1_TASKS)
                for c in s["qs"]:
                    a = F._ans(R3._value(recs[c], weights.get(c, {}), toks, s["mem"]), F.DAY1_TASKS)
                    if col == "Z+K":
                        if a != prev[c]:
                            marks.pop(c, None)
                            notes[c] = R2.CONFLICT_SOLVED if held.get(c) else R2.CONFLICT_NONE
                        elif held.get(c):
                            marks[c] = B.MARK_CONFLICT
                            notes[c] = R2.CONFLICT_OPEN
                            ever.add(c)
                    prev[c] = a
            cells, vals = _cells(s, recs, weights, toks, marks, s["qs"])
            pc, _ = _cells(s, recs, weights, toks, {}, s["ps"])
            res[col] = dict(欄=cells, 現在の点差=vals, 途中で競合に成った=len(ever), 食い違いの欄=notes if col == "Z+K" else "記録なし",
                            受け入れた根拠=sum(len([n for n in recs[c]["読んだ番号"] if n not in s["rec1"][c]["読んだ番号"]]) + len(held.get(c, [])) for c in s["qs"]),
                            正しい訂正が壊れた=len(s["ps"]) - pc[CELLS[0]])
        out[kind] = res
    return out


def measure_swap(s):
    rows, reps = _rows(s, B.WORLDS[0])
    out = {}
    for col in SWAP:
        if col == SWAP[0]:
            weights, marks = z_start(s)
        else:
            sw = copy.deepcopy(rows)
            moved = []
            for r, rep in zip(sw, reps):
                if r["結果"] == "反証" and r["付けた"] in s["qs"]:
                    other = r["付けた"].split("_")[0] + "_P"                              # 同じ物を扱う別の用件へ、意図的に入れ替える
                    v, why = P.verdict(s["rec1"][other], rep["語の並び"], s["mem"])
                    r.update(付けた=other, 結果=v, 理由=why)
                    moved.append((r["後報"], other, v))
            if col == SWAP[1]:
                weights = {o: {n: 0.0 for n in s["rec1"][o]["履歴"][-1]["足した番号"]} for _, o, _ in moved}
                marks = {}
            else:
                _, log, _ = B.revert(s["rec1"], sw, B.COMPARE[2])
                weights = {e["記録"]: {n: 0.0 for n in s["rec1"][e["記録"]]["履歴"][-1]["足した番号"]} for e in log if e["した事"] == "戻した"}
                marks = {e["記録"]: e["印"] for e in log if e["した事"] == "保留"}
            out.setdefault("入れ替えた後報", [list(m) for m in moved])
        q, _ = _cells(s, s["rec1"], weights, s["base"], marks, s["qs"])
        p, pv = _cells(s, s["rec1"], weights, s["base"], marks, s["ps"])
        out[col] = dict(対象側に残った誤った訂正=q[CELLS[0]], 無関係側で壊れた正しい訂正=len(s["ps"]) - p[CELLS[0]] - p[CELLS[3]], 競合の印=q[CELLS[3]] + p[CELLS[3]],
                        重みを変えた記録=sorted(weights), 無関係側の現在の点差=pv)
    return out


def measure():
    s = _setup()
    snap = copy.deepcopy(s["rec1"])
    out = dict(世界=measure_worlds(s), 入力=measure_inputs(s), 検査1=measure_cross(s), 検査2=measure_conflict(s), 入れ替え=measure_swap(s))
    out["元の記録が不変"] = s["rec1"] == snap
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(measure(), ensure_ascii=False, indent=1, default=str))
