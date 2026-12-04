"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #191、固定点 = #192）: 点差の 2 つの欄と、寄与を 1 / 1/2 / 0 にする感度比べ（141 節、開発比べ、作り物）。

(1) 記録の点差を 2 つに分ける: 変更時の点差（今の点差の値そのまま = 最後に解釈を変えた時点の値）と、現在の点差（今ある根拠からの再計算）。
    現在の点差は 2 通り: ア = 読んだ発話（反証された物を除く）の和 / イ = ア + その記録に付いた後報の中身（各 1 回）+ 競合で持っている発話。
    対象 = 139 節の 72 状態 + 140 節 検査 2 の 40 状態 = 112。段 1 = 判断を変えずに照合。段 2 = 現在値を判断に使った時だけの違い。
    採点の欄は 正しく断定 / 誤って断定 / 確定を避けた（保留・競合）に分ける。
(2) 戻す代わりに、対象の更新の根拠の発話を「読んだ番号」に残したまま重み（1 / 1/2 / 0）を付け、現在の点差（ア、重み付きの和）で解釈を決める。
    重みを変えるのは 138 節の規則のまま一度だけ。出典の選択は 参照 / 自動 を別集計。1/2 は手置きの感度比べで、既定にも学習値にもしない。
130 節の reflect / undo、閾値、時刻規則は変えない。乱数は使わない。重みと和は float32。
"""
from __future__ import annotations

import copy

import numpy as np

import i49zzzzz_pipeline as P
import i49zzzzz_reflect as F
import i49zzzzz_rollback as B
import i49zzzzz_rollback2 as R2
import i49zzzzz_task_reference as TR
import i49zzzzz_unseen176 as U
import i49zzzzz_reread as X

VALUES = ("ア 読んだ発話だけ", "イ 後報と競合も足す")
CLASSES = ("一致", "大きさだけ違う", "符号も違う", "現在値 0")
SCORE = ("正しく断定", "誤って断定", "確定を避けた", "採点なし")
WEIGHTS = (1.0, 0.5, 0.0)
PICK = ("参照", "自動")


def _d(toks, mem):
    return F._diff([toks], mem, F.DAY1_TASKS)


def _reports(mem):
    """「基本」の世界で各記録に付いた後報の中身（採点の札は使わない。選ぶ段の実出力）。→ {記録: [語の並び]}。"""
    conv, later, gold, texts, follow = U.day1()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    reps = B.reports(B.WORLDS[0], rec0, rec1, follow)
    rows, _ = B.select(rec1, texts, reps, mem)
    out = {}
    for row, rep in zip(rows, reps):
        if row["付けた"] is not None and row["結果"] in ("支持", "反証"):
            out.setdefault(row["付けた"], []).append(rep["語の並び"])
    return out


def states():
    """112 状態。→ [dict(出所, 記録, rec, toks {番号: 語の並び}, 反証された番号, 正解)]。"""
    s = R2.start_state()
    start, later, conv, mem, gold = s["start"], s["later"], s["conv"], s["mem"], s["gold"]
    base = {}
    for c in conv:
        for num, _, t in c["発話"]:
            base[num] = t
    out = []
    for kind in B.INPUTS:
        feed = later + B.new_inputs(kind, later, s["rec1"])
        toks = dict(base, **{u["番号"]: u["語の並び"] for u in feed})
        for g in B.GUARDS:
            after, _, _ = F.reflect(start, conv, B.guard(start, feed, g)[0], mem, F.DAY1_TASKS)
            for cid, r in after.items():
                out.append(dict(出所=f"139 節・{kind}・{g}", 記録=cid, rec=r, toks=toks, 正解=gold[cid]))
    qs = [c for c in start if c.endswith("_Q")]
    for kind in R2.INPUTS2:
        for col in R2.COLS2:
            state, seen = copy.deepcopy(start), []
            for w in R2.waves_for(kind, qs):
                seen = seen + w
                state = R2.step(state, conv, later, seen, mem, col)
            toks = dict(base, **{u["番号"]: u["語の並び"] for u in later + seen})
            for cid, r in state.items():
                if cid in qs:
                    t = R2.TRUTH2[kind]
                    want = None if t is None else (start[cid]["解釈"] if t == "訂正前" else s["rec1"][cid]["解釈"])
                else:
                    want = gold[cid]
                out.append(dict(出所=f"140 節・{kind}・{col}", 記録=cid, rec=r, toks=toks, 正解=want))
    return out, mem


def current(st, mem, reports, value):
    """現在の点差。"""
    r = st["rec"]
    bad = {v["番号"] for v in r.get("反証された根拠", [])}
    v = sum(_d(st["toks"][n], mem) for n in r["読んだ番号"] if n not in bad)
    if value == VALUES[1]:
        v += sum(_d(t, mem) for t in reports.get(st["記録"], []))
        v += sum(_d(st["toks"][n], mem) for n in r.get("競合の出典", []) if n not in r["読んだ番号"])
    return v


def _score(ans, st):
    if st["rec"].get("印") == B.MARK_CONFLICT or ans in TR.HOLDS:
        return SCORE[2]
    if st["正解"] is None:
        return SCORE[3]
    return SCORE[0] if ans == st["正解"] else SCORE[1]


def measure_current():
    sts, mem = states()
    reports = _reports(mem)
    out = dict(状態=len(sts), 変更時の点差で判断=dict.fromkeys(SCORE, 0), 値={})
    for st in sts:
        out["変更時の点差で判断"][_score(st["rec"]["解釈"], st)] += 1
    for value in VALUES:
        cls, score = dict.fromkeys(CLASSES, 0), dict.fromkeys(SCORE, 0)
        changed, to_hold, rows = 0, 0, []
        for st in sts:
            r = st["rec"]
            v = current(st, mem, reports, value)
            if v == 0:
                k = CLASSES[3]
            elif v == r["点差"]:
                k = CLASSES[0]
            elif (v > 0) == (r["点差"] > 0):
                k = CLASSES[1]
            else:
                k = CLASSES[2]
            cls[k] += 1
            ans = F._ans(v, F.DAY1_TASKS)
            conflict = r.get("印") == B.MARK_CONFLICT
            if not conflict and ans != r["解釈"]:
                changed += 1
                to_hold += ans in TR.HOLDS
            s0, s1 = _score(r["解釈"], st), _score(ans, st)
            score[s1] += 1
            if k != CLASSES[0] or s0 != s1:
                rows.append(dict(出所=st["出所"], 記録=st["記録"], 変更時の点差=r["点差"], 現在の点差=v, 区分=k, 解釈=r["解釈"], 現在値での解釈=ans, 競合の印=conflict, 採点=[s0, s1]))
        out["値"][value] = dict(照合=cls, 現在値で判断=score, 解釈が変わった=changed, うち保留に成った=to_hold,
                              翌日の再読が変わった=0, 食い違う行=rows)
    out["翌日の再読の注"] = "132 節の判断（decide）は初回の点差の組と経験だけを読み、記録の点差を読まない。道が無いので 0（測った数ではない）。"
    return out


# ---- (2) 寄与を 1 / 1/2 / 0 にする ----
def _value(rec, weights, toks, mem):
    v = np.float32(0)
    for n in rec["読んだ番号"]:
        v += np.float32(weights.get(n, 1.0)) * np.float32(_d(toks[n], mem))
    return float(v)


def weigh(rec1, rows, pick, w):
    """対象の更新の根拠の発話に重み w を一度だけ付ける。→ ({記録: {番号: 重み}}, 対象の記録)。rec1 は変えない。"""
    _, log, _ = B.revert(rec1, rows, B.COMPARE[1] if pick == PICK[0] else B.COMPARE[2])
    weights, targets = {}, []
    for e in log:
        if e["した事"] != "戻した":
            continue
        cid = e["記録"]
        targets.append(cid)
        weights[cid] = {n: w for n in rec1[cid]["履歴"][-1]["足した番号"]}
    return weights, targets


def measure_weight():
    conv, later, gold, texts, follow = U.day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    snap = copy.deepcopy(rec1)
    base = {u["番号"]: u["語の並び"] for u in later}
    for c in conv:
        for num, _, t in c["発話"]:
            base[num] = t
    qs = [c for c in rec1 if c.endswith("_Q")]
    ps = [c for c in rec1 if c.endswith("_P")]

    def tally(recs, weights, toks):
        val = {c: _value(recs[c], weights.get(c, {}), toks, mem) for c in recs}
        ans = {c: F._ans(val[c], F.DAY1_TASKS) for c in recs}
        return val, ans

    out = dict(世界={}, 基本の後の入力={})
    for world in B.WORLDS:
        reps = B.reports(world, rec0, rec1, follow)
        rows, _ = B.select(rec1, texts, reps, mem)
        for r, rep in zip(rows, reps):
            r["参照の結果"] = None if rep["正しい記録"] is None or rep["引用元"] is not None else P.verdict(rec1[rep["正しい記録"]], rep["語の並び"], mem)[0]
        res = {}
        for pick in PICK:
            for w in WEIGHTS:
                weights, targets = weigh(rec1, rows, pick, w)
                val, ans = tally(rec1, weights, base)
                res[f"{pick}・重み {w:g}"] = dict(
                    対象=targets, 重み={c: list(v.values()) for c, v in weights.items()},
                    誤った訂正が残る=sum(ans[c] == rec1[c]["解釈"] for c in qs), 保留=sum(ans[c] in TR.HOLDS for c in qs), 訂正前へ戻る=sum(ans[c] == rec0[c]["解釈"] for c in qs),
                    正しい訂正の喪失=sum(ans[c] != rec1[c]["解釈"] for c in ps),
                    他の記録への漏れ=sum((c in weights or val[c] != rec1[c]["点差"]) for c in rec1 if c not in targets),
                    現在の点差=val, 元の記録が不変=rec1 == snap)
        out["世界"][world] = res
    reps = B.reports(B.WORLDS[0], rec0, rec1, follow)
    rows, _ = B.select(rec1, texts, reps, mem)
    report_toks = {row["付けた"]: rep["語の並び"] for row, rep in zip(rows, reps) if row["結果"] == "反証"}
    for kind in B.INPUTS:
        feed = later + B.new_inputs(kind, later, rec1)
        toks = dict(base, **{u["番号"]: u["語の並び"] for u in feed})
        after, _, _ = F.reflect(rec1, conv, feed, mem, F.DAY1_TASKS)          # 130 節の規則だけで、どの発話を根拠に足すかを決める
        res = {}
        for w in WEIGHTS:
            weights, targets = weigh(rec1, rows, PICK[1], w)
            _, before = tally(rec1, weights, base)
            val, ans = tally(after, weights, toks)
            res[f"重み {w:g}"] = dict(
                足した発話=sum(len(after[c]["読んだ番号"]) - len(rec1[c]["読んだ番号"]) for c in qs),
                訂正の解釈=sum(ans[c] == rec1[c]["解釈"] for c in qs), 保留=sum(ans[c] in TR.HOLDS for c in qs), 訂正前の解釈=sum(ans[c] == rec0[c]["解釈"] for c in qs),
                訂正の解釈へ動いた=sum(before[c] != rec1[c]["解釈"] and ans[c] == rec1[c]["解釈"] for c in qs),
                訂正前の解釈へ動いた=sum(before[c] != rec0[c]["解釈"] and ans[c] == rec0[c]["解釈"] for c in qs),
                別の用件が変わった=sum(ans[c] != rec1[c]["解釈"] for c in ps), 現在の点差={c: val[c] for c in qs})
        out["基本の後の入力"][kind] = res
    # 確かめ: 重複の世界で重みが 2 回落ちない / 反証の後報の中身を和に足すと二重計上に成る量
    dup = out["世界"]["重複"][f"{PICK[1]}・重み 0.5"]
    out["重複で重みが落ちた回数"] = {c: len(v) for c, v in dup["重み"].items()}
    out["重複での重み"] = dup["重み"]
    w1, _ = weigh(rec1, rows, PICK[1], 0.5)
    out["反証の後報を和に足した時の点差（足さないのが決まり）"] = {c: dict(足さない=_value(rec1[c], w1.get(c, {}), base, mem), 足す=_value(rec1[c], w1.get(c, {}), base, mem) + _d(report_toks[c], mem)) for c in qs}
    return out


def measure():
    return dict(点差の二つの欄=measure_current(), 重み=measure_weight())


if __name__ == "__main__":
    import json
    print(json.dumps(measure(), ensure_ascii=False, indent=1, default=str))
