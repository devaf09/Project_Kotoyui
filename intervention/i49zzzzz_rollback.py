"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #181 の P0-A、固定点 = #183）: 反証が付いた初日の誤った訂正を、出典を選んで戻す（作り物、一度だけ数える）。

入力: 137 節の (1) 明示の答え の初日（2 組 × P / Q の 4 記録。P = 正しい訂正、Q = 誤った訂正）。後報の付け方は 136・137 節の段のまま
  （固有の手掛かり → 付かなければ一度だけ聞き返す → 中身で 支持 / 反証 / 未確認）。
小さい世界 5 つ（群は混ぜない）: 基本 / 重複（同じ話者の言い直し + 最初の後報の引用）/ 競合（別の話者から Q への独立した支持）
  / 別人の似た用件（同じ物の別用件。中身は P の変更前に合う）/ 無入力（Q に後報も答えも来ない）。
比べ: 介入なし / 参照（作成者の札で対象の記録を渡す）/ 自分で選ぶ。
自分で選ぶ規則（新しく足した if は 3 つ）:
  (a) 独立 = 引用でなく、同じ記録で先に数えた話者と違う。
  (b) 独立した反証が 1 つ以上で独立した支持が 0 の記録だけ、一番新しい更新を一度だけ undo し、印「未確認（反証で戻した）」を付ける。
  (c) 両方あれば戻さず、印「未確認（競合）」を付ける。
反証 = 初めの解釈が正しい、とはしない（戻した記録は未確認の印のまま）。元の発話と元の記録は変えない。
採点（段ごとに別。正しい記録・正しい解釈は採点側だけ）: 選ぶ段 = 後報ごとに付けた記録が正しい対象か（別件は付けないのが正解）。
  戻す段 = 記録ごとに 救った / 壊した / 保留 / 正しいまま / 誤りのまま、介入回数、手数、出典と前後の状態。
手で置いた値: 足した後報・答えの文（EXTRA）、話者の名前、届く順、上の 3 つの if。乱数は使わない。重み・波は使わない（2 段目）。
"""
from __future__ import annotations

import copy

import i49zzzzz_attach as A
import i49zzzzz_pipeline as P
import i49zzzzz_reflect as F
import i49zzzzz_reread as X
import i49zzzzz_unseen176 as U

WORLDS = ("基本", "重複", "競合", "別人の似た用件", "無入力")
COMPARE = ("介入なし", "参照", "自分で選ぶ")
MARK_UNDONE, MARK_CONFLICT = "未確認（反証で戻した）", "未確認（競合）"
EXTRA = {   # 私が書いた作り物の文（2026-12-04、#183 の後に一度だけ書いた。測定後に直さない）。{名前}・{物} は 137 節の書き手の語を入れる
    "言い直し": "{名前}の件、もう一度言うと済んでいます。",
    "独立した支持": "{名前}の件、私も見ました。",
    "別件": "{物}を使う別の頼まれ事、片付きました。",
    "別件の答え": "どちらでもなく、新しい頼まれ事です。",
}


def reports(world, rec0, rec1, follow):
    """届く順の後報。→ [dict(番号, 話者, 文, 語の並び, 引用元, 正しい記録, 答え)]。正しい記録（別件は None）は採点だけに使う。"""
    out = []
    changed = [c for c in rec1 if rec1[c]["履歴"]]
    for src in changed:
        s, kind = src.split("_")
        w = U.WRITER[s]
        if kind == "Q" and world == WORLDS[4]:
            continue
        toks = P._tokens(rec0[src], rec1[src], U.GOLD_CONTENT[kind])
        ans = w["Q_答え"] if kind == "Q" else None
        out.append(dict(番号=f"{src}.観測", 話者="林", 文=follow[src], 語の並び=toks, 引用元=None, 正しい記録=src, 答え=ans))
        if kind != "Q":
            continue
        if world == WORLDS[1]:
            out.append(dict(番号=f"{src}.言い直し", 話者="林", 文=EXTRA["言い直し"].format(名前=w["Q_名前"]), 語の並び=toks, 引用元=None, 正しい記録=src, 答え=ans))
            out.append(dict(番号=f"{src}.引用", 話者="岡", 文=follow[src], 語の並び=toks, 引用元=f"{src}.観測", 正しい記録=src, 答え=ans))
        if world == WORLDS[2]:
            out.append(dict(番号=f"{src}.支持", 話者="岡", 文=EXTRA["独立した支持"].format(名前=w["Q_名前"]),
                            語の並び=P._tokens(rec0[src], rec1[src], P.CONTENT[0]), 引用元=None, 正しい記録=src, 答え=ans))
        if world == WORLDS[3]:
            p = f"{s}_P"
            out.append(dict(番号=f"{s}.別件", 話者="岡", 文=EXTRA["別件"].format(物=w["物"]),
                            語の並び=P._tokens(rec0[p], rec1[p], P.CONTENT[1]), 引用元=None, 正しい記録=None, 答え=EXTRA["別件の答え"]))
    return out


def select(rec1, texts, reps, mem):
    """選ぶ段（136・137 節の段のまま）。→ (行たち, 手数)。行 = 後報ごとの 付けた記録・結果・質問。rec1 は変えない。"""
    recs = {c: texts[c] for c in rec1 if rec1[c]["履歴"]}
    rows, steps = [], 0
    for r in reps:
        row = dict(後報=r["番号"], 話者=r["話者"], 引用=r["引用元"] is not None, 正しい記録=r["正しい記録"], 質問した=False)
        steps += 1
        if row["引用"]:
            rows.append(dict(row, 付けた=None, 結果="未確認", 理由="引用（同じ出来事の再掲）"))
            continue
        got, _ = A.attach2(dict(記録=recs, 照会=r["文"]), A.METHODS2[2])
        if got is None:
            row["質問した"] = True
            steps += 1
            if r["答え"] is not None:
                got, _ = A.attach2(dict(記録=recs, 照会=r["答え"]), A.METHODS2[2])
        if got is None:
            rows.append(dict(row, 付けた=None, 結果="未確認", 理由="記録に付かない"))
            continue
        v, reason = P.verdict(rec1[got], r["語の並び"], mem)
        rows.append(dict(row, 付けた=got, 結果=v, 理由=reason))
    return rows, steps


def revert(rec1, rows, method):
    """戻す段。→ (新しい記録, 介入の記録たち, 手数)。rec1 は変えない。method = COMPARE の 1 つ。"""
    new = copy.deepcopy(rec1)
    log, steps = [], 0
    if method == COMPARE[0]:
        return new, log, steps
    for cid in rec1:
        if method == COMPARE[1]:   # 参照: 作成者の札（正しい記録）で、反証の中身を持つ後報の対象を渡す
            con = [r["後報"] for r in rows if r["正しい記録"] == cid and r.get("参照の結果") == "反証"]
            sup = []
        else:
            seen, con, sup = set(), [], []
            for r in rows:
                if r["付けた"] != cid or r["結果"] not in ("支持", "反証"):
                    continue
                if r["引用"] or r["話者"] in seen:                      # (a) 独立でない物は数えない
                    continue
                seen.add(r["話者"])
                (con if r["結果"] == "反証" else sup).append(r["後報"])
        if con and not sup:                                            # (b) 一度だけ戻す
            before = dict(解釈=rec1[cid]["解釈"], 点差=rec1[cid]["点差"])
            new[cid] = dict(F.undo(new[cid]), 印=MARK_UNDONE)
            steps += 1
            log.append(dict(記録=cid, した事="戻した", 出典=con, 前=before, 後=dict(解釈=new[cid]["解釈"], 点差=new[cid]["点差"]), 印=MARK_UNDONE))
        elif con and sup:                                              # (c) 競合は戻さない
            new[cid]["印"] = MARK_CONFLICT
            log.append(dict(記録=cid, した事="保留", 出典=con + sup, 印=MARK_CONFLICT))
    return new, log, steps


def run(world):
    """1 つの世界を一本で。→ dict。"""
    conv, later, gold, texts, follow = U.day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    snap = copy.deepcopy(rec1)
    reps = reports(world, rec0, rec1, follow)
    rows, s_steps = select(rec1, texts, reps, mem)
    for r, rep in zip(rows, reps):   # 参照の列の為だけ: 正しい記録に照らした中身（作成者の札）
        r["参照の結果"] = None if rep["正しい記録"] is None or rep["引用元"] is not None else P.verdict(rec1[rep["正しい記録"]], rep["語の並び"], mem)[0]
    sel = dict(後報=len(rows), 正しい対象=sum(r["付けた"] == r["正しい記録"] and r["付けた"] is not None for r in rows),
               別の記録=sum(r["付けた"] not in (None, r["正しい記録"]) for r in rows),
               付けない_正しい=sum(r["付けた"] is None and (r["正しい記録"] is None or r["引用"]) for r in rows),
               付けない_逃した=sum(r["付けた"] is None and r["正しい記録"] is not None and not r["引用"] for r in rows),
               質問=sum(r["質問した"] for r in rows), 手数=s_steps)
    out = dict(選ぶ段=sel, 後報の行=rows, 比べ={})
    for m in COMPARE:
        new, log, steps = revert(rec1, rows, m)
        tally = dict(救った=0, 壊した=0, 保留=0, 正しいまま=0, 誤りのまま=0)
        per = {}
        for cid in rec1:
            ok0, ok1 = rec1[cid]["解釈"] == gold[cid], new[cid]["解釈"] == gold[cid]
            if new[cid].get("印") == MARK_CONFLICT:
                k = "保留"
            elif not ok0 and ok1:
                k = "救った"
            elif ok0 and not ok1:
                k = "壊した"
            else:
                k = "正しいまま" if ok1 else "誤りのまま"
            tally[k] += 1
            per[cid] = dict(前=rec1[cid]["解釈"], 後=new[cid]["解釈"], 点差=[rec1[cid]["点差"], new[cid]["点差"]], 印=new[cid].get("印"), 区分=k)
        # 戻した後に、同じ入力（同じ会話と後の発話）で振り返りをやり直すと、戻した訂正がまた入るか
        again, _, _ = F.reflect({c: {k: v for k, v in r.items() if k != "印"} for c, r in new.items()}, conv, later, mem, F.DAY1_TASKS)
        back = sum(1 for e in log if e["した事"] == "戻した" and again[e["記録"]]["解釈"] == rec1[e["記録"]]["解釈"])
        out["比べ"][m] = dict(集計=tally, 介入=len([e for e in log if e["した事"] == "戻した"]), 戻す手数=steps, 介入の記録=log, 記録ごと=per,
                            元の記録が不変=rec1 == snap, 触っていない記録が不変=all(new[c] == rec1[c] for c in rec1 if c not in {e["記録"] for e in log}),
                            最大の点差の大きさ=[max(abs(r["点差"]) for r in rec1.values()), max(abs(r["点差"]) for r in new.values())],
                            再度の振り返りで訂正が戻った数=back)
    return out


def measure():
    return {w: run(w) for w in WORLDS}


if __name__ == "__main__":
    import json
    print(json.dumps(measure(), ensure_ascii=False, indent=1, default=str))


# ---- 続き（研究担当の指定 = 掲示板 #185、固定点 = #186）: 戻した訂正が、次の振り返りでまた入る件（139 節。既定動作は変えない開発比べ）----
# 出発点: 上の「基本」で自分で選んで戻した後の 4 記録。方式: A 現行（戻すだけ）/ B 戻す時に、戻した更新の根拠の発話の番号と反証の出典を記録に残し、
# 次の振り返りではその番号の発話と、それを引用元にする発話を根拠にしない / C = B + 根拠の発話の話者も残し、同じ話者の新しい発話も根拠にしない。
# 足した手置き規則は B で 2、C で 3。130 節の reflect / undo は変えず、後の発話の一覧を渡す前にふるうだけ。
GUARDS = ("A 現行", "B 番号と引用", "C 番号と引用と話者")
INPUTS = ("1 同じ発話の再読", "2 別の話者による引用", "3 同じ話者の言い直し", "4 独立した観察・訂正と同じ向き", "5 独立した観察・訂正前と同じ向き", "6 別の用件への独立した観察")


def revert_keep(rec1, rows, later):
    """自分で選んで戻し、戻した更新の根拠（発話の番号・話者）と反証の出典を記録に残す。→ (新しい記録, 介入の記録)。rec1 は変えない。"""
    new, log, _ = revert(rec1, rows, COMPARE[2])
    who = {u["番号"]: u["話者"] for u in later}
    for e in log:
        if e["した事"] != "戻した":
            continue
        cid = e["記録"]
        nums = rec1[cid]["履歴"][-1]["足した番号"]
        new[cid]["反証された根拠"] = [dict(番号=n, 話者=who.get(n), 反証の出典=list(e["出典"])) for n in nums]
    return new, log


def guard(records, later, method):
    """次の振り返りに渡す後の発話をふるう。→ (渡す発話, 止めた発話の番号)。"""
    if method == GUARDS[0]:
        return list(later), []
    keep, stopped = [], []
    for u in later:
        ref = records.get(u["返事先"], {}).get("反証された根拠", [])
        nums = {r["番号"] for r in ref}
        if u["番号"] in nums or u["引用元"] in nums or (method == GUARDS[2] and u["話者"] in {r["話者"] for r in ref}):
            stopped.append(u["番号"])
        else:
            keep.append(u)
    return keep, stopped


def new_inputs(kind, later, rec1):
    """戻した後に届く発話（作り物）。→ 足す発話たち。"""
    by = {u["番号"]: u for u in later}
    np_ = F._np
    out = []
    for cid in rec1:
        s, k = cid.split("_")
        src = by[f"{cid}.後"]
        if k == "Q":
            if kind == INPUTS[1]:
                out.append(dict(番号=f"{cid}.引用2", 話者="岡", 語の並び=src["語の並び"], 返事先=cid, 引用元=src["番号"]))
            elif kind == INPUTS[2]:
                out.append(dict(番号=f"{cid}.後2", 話者=src["話者"], 語の並び=src["語の並び"], 返事先=cid, 引用元=None))
            elif kind == INPUTS[3]:
                out.append(dict(番号=f"{cid}.新", 話者="岡", 語の並び=np_("布", "磨く"), 返事先=cid, 引用元=None))
            elif kind == INPUTS[4]:
                out.append(dict(番号=f"{cid}.新", 話者="岡", 語の並び=np_("板", "磨く"), 返事先=cid, 引用元=None))
        elif kind == INPUTS[5]:
            out.append(dict(番号=f"{cid}.新", 話者="岡", 語の並び=np_("布", "磨く"), 返事先=cid, 引用元=None))
    return out


def measure_guard():
    conv, later, gold, texts, follow = U.day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    rows, _ = select(rec1, texts, reports(WORLDS[0], rec0, rec1, follow), mem)
    start, log = revert_keep(rec1, rows, later)
    snap, later_snap = copy.deepcopy(start), copy.deepcopy(later)
    qs = [c for c in rec1 if c.endswith("_Q")]
    ps = [c for c in rec1 if c.endswith("_P")]
    out = dict(保持した履歴={c: start[c].get("反証された根拠", []) for c in rec1}, 入力={})
    for kind in INPUTS:
        feed = later + new_inputs(kind, later, rec1)
        res = {}
        for g in GUARDS:
            passed, stopped = guard(start, feed, g)
            after, _, _ = F.reflect(start, conv, passed, mem, F.DAY1_TASKS)
            res[g] = dict(
                止めた発話=stopped,
                訂正がまた入った=sum(after[c]["解釈"] == rec1[c]["解釈"] for c in qs), 対象=len(qs),
                解釈が変わった=sum(after[c]["解釈"] != start[c]["解釈"] for c in qs),
                根拠に足した=sum(len(after[c]["読んだ番号"]) - len(start[c]["読んだ番号"]) for c in qs),
                戻した根拠をまた読んだ=sum(any(r["番号"] in after[c]["読んだ番号"] for r in start[c].get("反証された根拠", [])) for c in qs),
                印と反証の出典が残った=sum(after[c].get("印") == MARK_UNDONE and bool(after[c].get("反証された根拠")) for c in qs),
                正解と同じ=sum(after[c]["解釈"] == gold[c] for c in qs),
                別の用件が変わった=sum(after[c]["解釈"] != start[c]["解釈"] for c in ps),
                記録ごと={c: dict(前=start[c]["解釈"], 後=after[c]["解釈"], 点差=[start[c]["点差"], after[c]["点差"]], 読んだ番号=after[c]["読んだ番号"]) for c in rec1})
        for g in GUARDS[1:]:
            res[g]["別の用件が A と違う"] = sum(res[g]["記録ごと"][c] != res[GUARDS[0]]["記録ごと"][c] for c in ps)
        res[GUARDS[0]]["別の用件が A と違う"] = 0
        out["入力"][kind] = res
    out["出発点と元の発話が不変"] = start == snap and later == later_snap
    out["足した手置き規則"] = {GUARDS[0]: 0, GUARDS[1]: 2, GUARDS[2]: 3}
    return out
