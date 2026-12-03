"""I49zzzzz 段 9 の下調べ: 休止中の振り返り（研究担当の指定 = 掲示板 #159。私が作る小さい架空の 2 日分。未確定の試し）。

読み方は 127・128 節と同じ日誌読み（`i49zzzzz_demo_log` の物と動作と組の和、発話ごとに一度だけ数える）。
初日: 会話ごとに最後の一言だけで解釈し、記録（解釈・点差・読んだ発話の番号・出典の話者）を残す。後から、どの会話への返事かの繋がりだけを持つ発話が届く。
休止中の振り返り: 後から繋がった未読の発話が有る記録だけを選ぶ。元の記録に無い発話の番号で、元と違う話者の物だけを新しい根拠として足す（同じ発話の再提示 = 引用元が同じ番号の物は足さない）。
  点差の符号が変わった時だけ解釈を更新し、前の解釈と足した番号を残す（取り消せる）。正解・評価の札は入れない。
方式: ① 振り返りなし、② 過去の解釈だけ直す、③ 直す + 経験を持ち越す。
  経験 = 初回の点差の大きさの組（0 / 1 / 2 以上）ごとに、振り返りで 解釈が変わった数（役立った）と 保留に落ちた数（崩した）、出典の記録の番号。どちらも本人に見える事だけで数える（正解は使わない）。
翌日（別の作業・別の日誌・別の言い回し）: ①② は初回が保留の時だけ読み直す。③ は経験で 役立った > 崩した の組でも読み直す。読み直す一言は 128 節の ④（日誌の点差の絶対値が一意に最大で正）。
手で置いた値: 作り物の語・日誌・会話、点差の組の境（0 / 1 / 2 以上）、役立った > 崩した の規則、返事の繋がりは 1 段、読み直しは 1 つ。乱数は使わない。波は使わない（経験を波で持つのは次の段）。
"""
from __future__ import annotations

import i49zzzzz_demo_log as D
import i49zzzzz_reread as X
import i49zzzzz_task_reference as R

KIND = D.SUM
METHODS = ("① 振り返りなし", "② 過去の解釈だけ直す", "③ 直す + 経験を持ち越す")
DAY1_TASKS = X.TASKS                     # 棚・窓（日誌は X.diaries）
DAY2_TASKS = ("台所", "庭")
_np = X._np


def day2_diaries():
    """翌日の日誌（別の作業）。甲 = 皿・洗う、乙 = 葉・掃く、袋・運ぶ は両方に 1 回ずつ。"""
    return D.memory([{"作業": DAY2_TASKS[0], "語の並びたち": [_np("皿", "洗う"), _np("袋", "運ぶ")]}, {"作業": DAY2_TASKS[1], "語の並びたち": [_np("葉", "掃く"), _np("袋", "運ぶ")]}])


def bucket(d):
    d = abs(d)
    return "0" if d == 0 else ("1" if d == 1 else "2 以上")


def _diff(toks_list, mem, tasks):
    a, b = tasks
    d = 0
    for t in toks_list:
        rk = D.keys(t)
        d += D.points(rk, mem, a, KIND) - D.points(rk, mem, b, KIND)
    return d


def _ans(d, tasks):
    return tasks[0] if d > 0 else (tasks[1] if d < 0 else R.UNDECIDABLE)


def day1():
    """→ (会話たち, 後の発話たち, 正解)。会話 = dict(ID, 発話=[(番号, 話者, 語の並び)])。後の発話 = dict(番号, 話者, 語の並び, 返事先, 引用元)。正解は採点だけに使う。"""
    A, B = DAY1_TASKS
    W = _np("天気", "話す")
    conv, later, gold = [], [], {}

    def add(cid, last, who, truth, after=None, after_who="森", quote=None):
        conv.append(dict(ID=cid, 発話=[(f"{cid}.1", "佐", W), (f"{cid}.2", who, last)]))
        gold[cid] = truth
        if after is not None:
            later.append(dict(番号=f"{cid}.後", 話者=after_who, 語の並び=after, 返事先=cid, 引用元=quote))

    add("訂正_甲", _np("布", "運ぶ"), "鈴", A, after=_np("板", "磨く"))          # 初回 -1（乙）、後の一言で +1（甲）
    add("訂正_乙", _np("板", "運ぶ"), "鈴", B, after=_np("布", "磨く"))          # 初回 +1（甲）、後の一言で −1（乙）
    add("決め手なし", _np("箱", "運ぶ"), "鈴", None, after=W)                   # 0 のまま
    add("最初から正しい", _np("板", "磨く"), "鈴", A, after=_np("板", "運ぶ"))   # +2 → +3
    add("誤修正の罠", _np("板", "運ぶ"), "鈴", A, after=_np("布", "磨く"))       # +1（正しい）→ −1。後の一言は別件（作成者の札、本人には見えない）
    add("同じ一言の再提示", _np("布", "運ぶ"), "鈴", B, after=_np("布", "運ぶ"), after_who="鈴", quote="同じ一言の再提示.2")
    return conv, later, gold


def first_read(conv, mem, tasks):
    """初日の初回: 最後の一言だけ。→ {会話: 記録}。"""
    out = {}
    for c in conv:
        n, who, toks = c["発話"][-1]
        d = _diff([toks], mem, tasks)
        out[c["ID"]] = dict(解釈=_ans(d, tasks), 点差=d, 読んだ番号=[n], 出典の話者=[who], 履歴=[])
    return out


def reflect(records, conv, later, mem, tasks):
    """休止中の振り返り。→ (新しい記録, 経験 {組: dict(役立った, 崩した, 出典)}, 手数)。records は変えない。"""
    new = {k: dict(v, 読んだ番号=list(v["読んだ番号"]), 出典の話者=list(v["出典の話者"]), 履歴=list(v["履歴"])) for k, v in records.items()}
    by = {c["ID"]: c for c in conv}
    exp = {}
    steps = 0
    for cid, rec in new.items():
        links = [u for u in later if u["返事先"] == cid and u["番号"] not in rec["読んだ番号"]]
        if not links:
            continue
        steps += len(links)
        toks = [t for n, _, t in by[cid]["発話"] if n in rec["読んだ番号"]]
        added = []
        for u in links:
            if u["引用元"] in rec["読んだ番号"] or u["話者"] in rec["出典の話者"]:
                continue                                   # 同じ発話の再提示・同じ話者は新しい根拠にしない
            toks.append(u["語の並び"])
            added.append(u["番号"])
        b = bucket(rec["点差"])
        e = exp.setdefault(b, dict(役立った=0, 崩した=0, 出典=[]))
        if not added:
            continue
        d = _diff(toks, mem, tasks)
        t = _ans(d, tasks)
        if t != rec["解釈"]:
            rec["履歴"].append(dict(前の解釈=rec["解釈"], 前の点差=rec["点差"], 足した番号=added))
            if t in R.HOLDS:
                e["崩した"] += 1
            else:
                e["役立った"] += 1
            e["出典"].append(cid)
            rec["解釈"], rec["点差"] = t, d
        rec["読んだ番号"] += added
    return new, exp, steps


def undo(rec):
    """一番新しい更新を取り消す。"""
    if not rec["履歴"]:
        return rec
    h = rec["履歴"][-1]
    out = dict(rec, 解釈=h["前の解釈"], 点差=h["前の点差"], 履歴=rec["履歴"][:-1])
    out["読んだ番号"] = [n for n in rec["読んだ番号"] if n not in h["足した番号"]]
    return out


def day2():
    """翌日の 8 会話（別の書き手の言い回し: 間の一言は 雨・降る）。→ [dict(ID, 種類, 発話=[(話者, 役割, 語の並び)], 候補, 正解)]。"""
    A, B = DAY2_TASKS
    R_ = _np("雨", "降る")
    rows = []

    def add(cid, kind, earlier, last, truth):
        us = [("木", "問い", X._ask(A)), ("林", "問い", X._ask(B)), ("岡", "発話", earlier), ("岡", "発話", R_), ("岡", "発話", last)]
        rows.append(dict(ID=cid, 種類=kind, 発話=us, 候補=[A, B], 正解=truth))

    add("弱い取り違え_甲", "弱い・前に決め手", _np("皿", "洗う"), _np("葉", "運ぶ"), A)
    add("弱い取り違え_乙", "弱い・前に決め手", _np("葉", "掃く"), _np("皿", "運ぶ"), B)
    add("弱いが正しい・前も同じ側_甲", "弱い・前も同じ側", _np("皿", "洗う"), _np("皿", "運ぶ"), A)
    add("弱いが正しい・前も同じ側_乙", "弱い・前も同じ側", _np("葉", "掃く"), _np("葉", "運ぶ"), B)
    add("弱いが正しい・前に別件", "弱い・前に別件", _np("葉", "掃く"), _np("皿", "運ぶ"), A)
    add("保留・前に決め手_甲", "保留・前に決め手", _np("皿", "洗う"), _np("袋", "運ぶ"), A)
    add("保留・前に決め手_乙", "保留・前に決め手", _np("葉", "掃く"), _np("袋", "運ぶ"), B)
    add("強く正しい", "強い", R_, _np("皿", "洗う"), A)
    return rows


def day2_run(row, mem, reread_buckets):
    """→ dict(初回, 後, 読み直した, 足した番号, 手数)。reread_buckets = 読み直す点差の組。"""
    n = len(row["発話"]) - 1
    d0 = _diff([row["発話"][n][2]], mem, row["候補"])
    t0 = _ans(d0, row["候補"])
    out = dict(初回=t0, 初回の点差=d0, 後=t0, 点差=d0, 読み直した=False, 足した番号=None, 手数=0)
    if bucket(d0) not in reread_buckets:
        return out
    j, looked = X.pick_by_content(row, mem, {n})
    out.update(読み直した=True, 手数=looked + (j is not None), 足した番号=j)
    if j is not None:
        d = _diff([row["発話"][n][2], row["発話"][j][2]], mem, row["候補"])
        out.update(後=_ans(d, row["候補"]), 点差=d)
    return out


def measure():
    conv, later, gold = day1()
    mem1 = X.diaries()
    rec0 = first_read(conv, mem1, DAY1_TASKS)
    lab = lambda t, g: "保留" if t in R.HOLDS else ("当たり" if t == g else "誤り")
    out = {}
    rows2, mem2 = day2(), day2_diaries()
    for m in METHODS:
        if m == METHODS[0]:
            rec, exp, steps = rec0, {}, 0
        else:
            rec, exp, steps = reflect(rec0, conv, later, mem1, DAY1_TASKS)
        past = dict(正しい修正=0, 誤修正=0, 未確定を保てた=0, 正しいまま保てた=0, 誤りのまま=0, 振り返りの手数=steps)
        per1 = {}
        for cid in rec0:
            g = gold[cid]
            a0, a1 = rec0[cid]["解釈"], rec[cid]["解釈"]
            if g is None:
                past["未確定を保てた"] += a1 in R.HOLDS
            elif a0 != g and a1 == g:
                past["正しい修正"] += 1
            elif a0 == g and a1 != g:
                past["誤修正"] += 1
            elif a1 == g:
                past["正しいまま保てた"] += 1
            else:
                past["誤りのまま"] += 1
            per1[cid] = dict(前=a0, 後=a1, 点差=[rec0[cid]["点差"], rec[cid]["点差"]], 足した=[h["足した番号"] for h in rec[cid]["履歴"]])
        buckets = {"0"}
        if m == METHODS[2]:
            buckets |= {b for b, e in exp.items() if e["役立った"] > e["崩した"]}
        nxt = dict(取り違え=0, 保留=0, 当たり=0, 有益な再読=0, 不要な再読=0, 有害な再読=0, 手数=0)
        per2 = {}
        for r in rows2:
            o = day2_run(r, mem2, buckets)
            a0, a1 = lab(o["初回"], r["正解"]), lab(o["後"], r["正解"])
            nxt["取り違え"] += a1 == "誤り"
            nxt["保留"] += a1 == "保留"
            nxt["当たり"] += a1 == "当たり"
            if o["読み直した"]:
                if a0 != "当たり" and a1 == "当たり":
                    nxt["有益な再読"] += 1
                elif a0 == "当たり" and a1 != "当たり":
                    nxt["有害な再読"] += 1
                else:
                    nxt["不要な再読"] += 1
            nxt["手数"] += o["手数"]
            per2[r["ID"]] = dict(前=a0, 後=a1, 点差=[o["初回の点差"], o["点差"]], 読み直した=o["読み直した"])
        out[m] = dict(過去=past, 経験={b: dict(役立った=e["役立った"], 崩した=e["崩した"], 出典=e["出典"]) for b, e in sorted(exp.items())},
                      翌日に読み直す組=sorted(buckets), 翌日=nxt, 初日の行ごと=per1, 翌日の行ごと=per2)
    return out


if __name__ == "__main__":
    import json
    res = measure()
    print(json.dumps({m: {k: v for k, v in r.items() if "行ごと" not in k} for m, r in res.items()}, ensure_ascii=False, indent=1))


# ---- 段 9 の続き（研究担当の指定 = 掲示板 #164）: 解釈の変更と「その変更が成功だった」経験の確定を分ける ----
# 変更した記録は、いったん未確認。後で届く観測が、同じ用件について変更後を支持すれば 支持、変更前を支持すれば 反証。
# 何も届かない・引用（同じ出来事の再掲）・別用件・両方に合う は未確認のまま。
# 用件の対応は 2 列: 参照 = 作成者が付けた用件の番号を渡す / 自力 = 観測が記録の読んだ発話と同じ物（名詞）を含めば同じ用件とみなす（手で置いた規則）。
# 明示の確認文は入れない（観測は物と動作の一言だけ）。採点の正解は使わない。
FOLLOW = ("独立した確認", "独立した反証", "似た別件の確認", "引用（再掲）", "両方に合う", "後報なし")
OBJ = {DAY1_TASKS[0]: "板", DAY1_TASKS[1]: "布"}
T_REFLECT, T_OBSERVE, T_DAY2 = 1, 2, 3        # 振り返り・観測が届く・翌日の始まり（模擬の時刻。手で置いた順）


def follow_up(cid, rec_before, rec_after, kind):
    """変更した記録 1 つに付ける後報。→ dict(番号, 話者, 語の並び, 返事先, 用件, 引用元, 届いた時刻) か None（後報なし）。
    用件 = 作成者の札（元の用件 = cid、別件 = cid + '.別'）。"""
    before, after = rec_before["解釈"], rec_after["解釈"]
    base = dict(番号=f"{cid}.観測", 話者="林", 返事先=cid, 用件=cid, 引用元=None, 届いた時刻=T_OBSERVE)
    if kind == FOLLOW[0]:
        return dict(base, 語の並び=_np(OBJ[after], "片付ける"))
    if kind == FOLLOW[1]:
        return dict(base, 語の並び=_np(OBJ[before], "片付ける"))
    if kind == FOLLOW[2]:
        return dict(base, 語の並び=_np(OBJ[after], "片付ける"), 用件=cid + ".別")
    if kind == FOLLOW[3]:
        src = rec_after["履歴"][-1]["足した番号"][0]
        return dict(base, 語の並び=None, 引用元=src)
    if kind == FOLLOW[4]:
        return dict(base, 語の並び=_np("箱", "片付ける"))
    return None


def judge(rec, conv_rows, later_by_id, obs, mem, tasks, column, now=T_DAY2):
    """変更した記録 rec に後報 obs を照らす。→ (支持 / 反証 / 未確認, 理由)。column = 参照 / 自力。now より後に届いた物は使わない。"""
    if obs is None:
        return "未確認", "後報なし"
    if obs["届いた時刻"] > now:
        return "未確認", "まだ届いていない"
    if obs["引用元"] is not None and (obs["引用元"] in rec["読んだ番号"] or obs["引用元"] in later_by_id):
        return "未確認", "引用（同じ出来事の再掲）"
    if column == "参照":
        same = obs["用件"] == obs["返事先"]
    else:
        objs = set()
        for n, _, t in conv_rows:
            if n in rec["読んだ番号"]:
                objs |= D.keys(t)["物"]
        for n in rec["読んだ番号"]:
            if n in later_by_id:
                objs |= D.keys(later_by_id[n]["語の並び"])["物"]
        same = bool(D.keys(obs["語の並び"])["物"] & objs)
    if not same:
        return "未確認", "別の用件"
    d = _diff([obs["語の並び"]], mem, tasks)
    t = _ans(d, tasks)
    if t in R.HOLDS:
        return "未確認", "両方に合う"
    prev = rec["履歴"][-1]["前の解釈"]
    return ("支持", "変更後を支持") if t == rec["解釈"] else (("反証", "変更前を支持") if t == prev else ("未確認", "どちらでもない"))


def confirm_table():
    """小さい対照: 変更時点まで同じ記録（正しい更新 2・誤更新 1）に、6 種の後報を 1 つずつ付ける。→ 行たち。"""
    conv, later, gold = day1()
    mem = X.diaries()
    rec0 = first_read(conv, mem, DAY1_TASKS)
    rec1, _, _ = reflect(rec0, conv, later, mem, DAY1_TASKS)
    by = {c["ID"]: c for c in conv}
    lid = {u["番号"]: u for u in later}
    rows = []
    for cid in rec1:
        if not rec1[cid]["履歴"]:
            continue
        kind_of = "正しい更新" if rec1[cid]["解釈"] == gold[cid] else "誤更新"
        for k in FOLLOW:
            obs = follow_up(cid, rec0[cid], rec1[cid], k)
            row = dict(記録=cid, 更新=kind_of, 後報=k, 出典=None if obs is None else f"{obs['番号']}（{obs['話者']}）",
                       引用元=None if obs is None else obs["引用元"], 届いた時刻=None if obs is None else obs["届いた時刻"], 変更の時刻=T_REFLECT)
            for col in ("参照", "自力"):
                row[col] = judge(rec1[cid], by[cid]["発話"], lid, obs, mem, DAY1_TASKS, col)
            rows.append(row)
    return rows


WORLDS = {
    "後報が本当の事を言う": {"正しい更新": FOLLOW[0], "誤更新": FOLLOW[1]},
    "後報なし": {"正しい更新": FOLLOW[5], "誤更新": FOLLOW[5]},
    "誤更新に似た別件の確認": {"正しい更新": FOLLOW[0], "誤更新": FOLLOW[2]},
}
POLICIES = ("即時成功扱い（#163 の ③）", "後報待ち・参照", "後報待ち・自力", "経験の持ち越しなし")


def experience(policy, world):
    """→ {組: dict(役立った, 崩した, 出典)}（本人に見える事だけ）。"""
    conv, later, gold = day1()
    mem = X.diaries()
    rec0 = first_read(conv, mem, DAY1_TASKS)
    rec1, exp_now, _ = reflect(rec0, conv, later, mem, DAY1_TASKS)
    if policy == POLICIES[0]:
        return exp_now
    if policy == POLICIES[3]:
        return {}
    by = {c["ID"]: c for c in conv}
    lid = {u["番号"]: u for u in later}
    col = "参照" if policy == POLICIES[1] else "自力"
    exp = {}
    for cid, rec in rec1.items():
        e = exp.setdefault(bucket(rec0[cid]["点差"]), dict(役立った=0, 崩した=0, 出典=[]))
        if not rec["履歴"]:
            continue
        kind_of = "正しい更新" if rec["解釈"] == gold[cid] else "誤更新"   # 世界の作り（どの後報が届くか）を決めるだけ。判定には渡さない
        obs = follow_up(cid, rec0[cid], rec, WORLDS[world][kind_of])
        v, _ = judge(rec, by[cid]["発話"], lid, obs, mem, DAY1_TASKS, col)
        if v == "支持":
            e["役立った"] += 1
            e["出典"].append(f"{cid}（支持 {obs['番号']}）")
        elif v == "反証":
            e["崩した"] += 1
            e["出典"].append(f"{cid}（反証 {obs['番号']}）")
    return exp


def measure_confirm():
    lab = lambda t, g: "保留" if t in R.HOLDS else ("当たり" if t == g else "誤対象")
    rows2, mem2 = day2(), day2_diaries()
    out = {}
    for w in WORLDS:
        for p in POLICIES:
            exp = experience(p, w)
            buckets = {"0"} | {b for b, e in exp.items() if e["役立った"] > e["崩した"]}
            n = dict(正答=0, 誤対象=0, 保留=0, 救った=0, 壊した=0, 不要な再読=0, 手数=0)
            for r in rows2:
                o = day2_run(r, mem2, buckets)
                a0, a1 = lab(o["初回"], r["正解"]), lab(o["後"], r["正解"])
                n["正答"] += a1 == "当たり"
                n["誤対象"] += a1 == "誤対象"
                n["保留"] += a1 == "保留"
                if o["読み直した"]:
                    n["救った"] += a0 != "当たり" and a1 == "当たり"
                    n["壊した"] += a0 == "当たり" and a1 != "当たり"
                    n["不要な再読"] += a0 == a1
                n["手数"] += o["手数"]
            out[f"{w} / {p}"] = dict(経験={b: dict(e) for b, e in sorted(exp.items())}, 翌日に読み直す組=sorted(buckets), 翌日=n)
    return out
