"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #188、固定点 = #189）: 戻した後に届く発話の、言い直しと再観察・競合・点差の照合（140 節、開発比べ、作り物）。

出発点は 139 節と同じ（138 節の「基本」で戻した後の 4 記録。分母は戻した記録 2）。130 節の reflect / undo は変えない。土台は 139 節の B（番号と引用）。
時刻（観察の時刻・反証の時刻）は作成者が発話に付ける印で、参照として渡す。
検査 1: 同じ人 / 別人 × 言い直し（別人なら伝聞）/ 実際の再観察 × 元が見える / 発話だけでは判別不能 = 8 条件。中身は全部、戻した訂正と同じ向き。
  元が見える = 言い直しには引用元の番号、再観察には観察の時刻（反証より後）が付く。判別不能 = どちらの印も無い。
  列: A 現行 / B 番号と引用 / C + 話者 / D = B + 同じ話者の発話は、観察の時刻が反証より後と分かる時だけ受け取る。
検査 2: 新しい観察を根拠に受け入れる事と、食い違いが解けたと確定する事を別の欄に記録する。
  列: R = B のまま再評価 / K = B + 反証が有効な記録に、反証と食い違う観察が来た時、観察の時刻が反証より後でなければ双方の出典を持ったまま未確認（競合）、後なら再評価。
検査 3: 139 節の全部の状態で、記録上の点差と、読んだ発話からの再計算を照合する（直さない）。
手で置いた値: 足した発話（話者 森・岡・原、語の並びは 130 節の物）、時刻の数（反証 2、後の観察 6）、D の規則 1、K の規則 2。乱数は使わない。
"""
from __future__ import annotations

import copy

import i49zzzzz_reflect as F
import i49zzzzz_reread as X
import i49zzzzz_rollback as B
import i49zzzzz_unseen176 as U

T_REFUTE, T_LATER = 2, 6
COLS1 = ("A 現行", "B 番号と引用", "C 番号と引用と話者", "D 番号と引用と後の時刻")
WHO = ("同じ人", "別人")
KIND = ("言い直し", "再観察")
VIS = ("元が見える", "判別不能")
COLS2 = ("R 再評価", "K 競合")
INPUTS2 = ("a1 同じ時点・訂正と同じ向き", "a2 後の時点・状態が変わった", "a3 a1 の後に a2", "a4 同じ時点・訂正前と同じ向き", "a5 時刻の印なし・訂正と同じ向き")
MARK_REEVAL = "再評価（後の観察）"
CONFLICT_OPEN, CONFLICT_SOLVED, CONFLICT_NONE = "未確定（競合）", "解けた（後の観察）", "無し"


def start_state():
    """→ dict(conv, later, gold, mem, rec1, start)。start = 戻した後の 4 記録（反証された根拠・解釈・時刻を持つ）。"""
    conv, later, gold, texts, follow = U.day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    rows, _ = B.select(rec1, texts, B.reports(B.WORLDS[0], rec0, rec1, follow), mem)
    start, _ = B.revert_keep(rec1, rows, later)
    for cid, r in start.items():
        if r.get("反証された根拠"):
            r["反証された解釈"], r["反証の時刻"] = rec1[cid]["解釈"], T_REFUTE
    return dict(conv=conv, later=later, gold=gold, mem=mem, rec1=rec1, start=start)


def _utt(cid, tag, who, toks, quote=None, t=None):
    return dict(番号=f"{cid}.{tag}", 話者=who, 語の並び=toks, 返事先=cid, 引用元=quote, 観察の時刻=t)


def guard1(records, feed, col):
    """検査 1 のふるい。→ 渡す発話。"""
    if col != COLS1[3]:
        return B.guard(records, feed, B.GUARDS[COLS1.index(col)])[0]
    keep = []
    for u in B.guard(records, feed, B.GUARDS[1])[0]:
        rec = records.get(u["返事先"], {})
        same = u["話者"] in {r["話者"] for r in rec.get("反証された根拠", [])}
        if same and not (u.get("観察の時刻") is not None and u["観察の時刻"] > rec["反証の時刻"]):     # D の規則
            continue
        keep.append(u)
    return keep


def cross_inputs(who, kind, vis, qs, by):
    """検査 1 の入力（条件 1 つ分）。"""
    new = []
    for cid in qs:
        src = by[f"{cid}.後"]
        speaker = src["話者"] if who == WHO[0] else "岡"
        seen = vis == VIS[0]
        new.append(_utt(cid, "追", speaker, src["語の並び"], quote=src["番号"] if seen and kind == KIND[0] else None, t=T_LATER if seen and kind == KIND[1] else None))
    return new


def measure_cross():
    s = start_state()
    start, later, conv, mem = s["start"], s["later"], s["conv"], s["mem"]
    by = {u["番号"]: u for u in later}
    qs = [c for c in start if c.endswith("_Q")]
    ps = [c for c in start if c.endswith("_P")]
    out = {}
    for who in WHO:
        for kind in KIND:
            for vis in VIS:
                new = cross_inputs(who, kind, vis, qs, by)
                res = {}
                for col in COLS1:
                    after, _, _ = F.reflect(start, conv, guard1(start, later + new, col), mem, F.DAY1_TASKS)
                    took = sum(u["番号"] in after[u["返事先"]]["読んだ番号"] for u in new)
                    res[col] = dict(根拠に入れた=took, 対象=len(new), 再発=took if kind == KIND[0] else 0, 取り逃し=(len(new) - took) if kind == KIND[1] else 0,
                                    訂正と同じ解釈=sum(after[c]["解釈"] == s["rec1"][c]["解釈"] for c in qs), 別件が変わった=sum(after[c] != start[c] for c in ps))
                out[f"{who}・{kind}・{vis}"] = res
    return out


def step(state, conv, later, seen_new, mem, col):
    """検査 2 の一回の振り返り。→ 新しい状態。state は変えない。seen_new = これまでに届いた新しい発話の全部。"""
    passed = B.guard(state, later + seen_new, B.GUARDS[1])[0]
    held = {}
    if col == COLS2[1]:
        keep = []
        for u in passed:
            rec = state.get(u["返事先"], {})
            if not rec.get("反証された根拠") or u["番号"] in rec["読んだ番号"] or u["番号"] not in {v["番号"] for v in seen_new}:
                keep.append(u)
                continue
            side = F._ans(F._diff([u["語の並び"]], mem, F.DAY1_TASKS), F.DAY1_TASKS)
            late = u.get("観察の時刻") is not None and u["観察の時刻"] > rec["反証の時刻"]
            if side == rec["反証された解釈"] and not late:                                   # K の規則 1: 競合として持つ
                held.setdefault(u["返事先"], []).append(u["番号"])
            else:                                                                            # K の規則 2: 後の観察は再評価に回す
                keep.append(u)
        passed = keep
    after, _, _ = F.reflect(state, conv, passed, mem, F.DAY1_TASKS)
    new_ids = {v["番号"] for v in seen_new}
    for cid, r in after.items():
        got = [n for n in r["読んだ番号"] if n in new_ids] + [n for n in held.get(cid, []) if n not in r.get("競合の出典", [])]
        r["受け入れた根拠"] = sorted(set(state[cid].get("受け入れた根拠", [])) | set(got))
        if col == COLS2[1] and r.get("反証された根拠"):
            r["競合の出典"] = list(dict.fromkeys(state[cid].get("競合の出典", []) + held.get(cid, [])))
            if r["解釈"] != state[cid]["解釈"]:
                r["印"] = MARK_REEVAL
                r["食い違い"] = CONFLICT_SOLVED if r["競合の出典"] else CONFLICT_NONE
            elif r["競合の出典"]:
                r["印"], r["食い違い"] = B.MARK_CONFLICT, CONFLICT_OPEN
            else:
                r["食い違い"] = CONFLICT_NONE
    return after


def waves_for(kind, qs):
    """検査 2 の入力（届く順の束）。"""
    toward, back = F._np("布", "磨く"), F._np("板", "磨く")      # 戻した訂正と同じ向き / 訂正前と同じ向き
    waves = []
    if kind in (INPUTS2[0], INPUTS2[2]):
        waves.append([_utt(c, "同時", "岡", toward, t=T_REFUTE) for c in qs])
    if kind in (INPUTS2[1], INPUTS2[2]):
        waves.append([_utt(c, "後日", "原", toward, t=T_LATER) for c in qs])
    if kind == INPUTS2[3]:
        waves.append([_utt(c, "同時", "岡", back, t=T_REFUTE) for c in qs])
    if kind == INPUTS2[4]:
        waves.append([_utt(c, "印なし", "岡", toward) for c in qs])
    return waves


TRUTH2 = {INPUTS2[0]: "訂正前", INPUTS2[1]: "訂正後", INPUTS2[2]: "訂正後", INPUTS2[3]: "訂正前", INPUTS2[4]: None}   # 採点だけ


def measure_conflict():
    s = start_state()
    start, later, conv, mem = s["start"], s["later"], s["conv"], s["mem"]
    qs = [c for c in start if c.endswith("_Q")]
    ps = [c for c in start if c.endswith("_P")]
    truth = TRUTH2
    out = {}
    for kind in INPUTS2:
        waves = waves_for(kind, qs)
        res = {}
        for col in COLS2:
            state, seen, trail = copy.deepcopy(start), [], []
            for w in waves:
                seen = seen + w
                state = step(state, conv, later, seen, mem, col)
                trail.append({c: dict(解釈=state[c]["解釈"], 印=state[c].get("印"), 食い違い=state[c].get("食い違い", "記録なし")) for c in qs})
            want = None if truth[kind] is None else {c: (start[c]["解釈"] if truth[kind] == "訂正前" else s["rec1"][c]["解釈"]) for c in qs}
            res[col] = dict(
                訂正と同じ解釈=sum(state[c]["解釈"] == s["rec1"][c]["解釈"] for c in qs), 対象=len(qs),
                競合の印=sum(state[c].get("印") == B.MARK_CONFLICT for c in qs),
                途中で競合に成った=sum(any(t[c]["印"] == B.MARK_CONFLICT for t in trail) for c in qs),
                受け入れた根拠=sum(len(state[c]["受け入れた根拠"]) for c in qs),
                食い違いの欄={c: state[c].get("食い違い", "記録なし") for c in qs},
                反証の出典が残った=sum(bool(state[c].get("反証された根拠")) for c in qs),
                採点_その時点の正解と同じ=None if want is None else sum(state[c]["解釈"] == want[c] for c in qs),
                別件が変わった=sum({k: v for k, v in state[c].items() if k != "受け入れた根拠"} != start[c] for c in ps), 経過=trail)
        out[kind] = res
    return out


def audit():
    """検査 3: 139 節の全部の状態（入力 6 × 方式 3 × 記録 4）で、記録上の点差と再計算を照合。→ dict。"""
    s = start_state()
    start, later, conv, mem = s["start"], s["later"], s["conv"], s["mem"]
    rows, n = [], 0
    for kind in B.INPUTS:
        feed = later + B.new_inputs(kind, later, s["rec1"])
        toks = {u["番号"]: u["語の並び"] for u in feed}
        for c in conv:
            for num, _, t in c["発話"]:
                toks[num] = t
        for g in B.GUARDS:
            after, _, _ = F.reflect(start, conv, B.guard(start, feed, g)[0], mem, F.DAY1_TASKS)
            for cid, r in after.items():
                n += 1
                bad = {v["番号"] for v in start[cid].get("反証された根拠", [])}
                full = F._diff([toks[x] for x in r["読んだ番号"]], mem, F.DAY1_TASKS)
                valid = F._diff([toks[x] for x in r["読んだ番号"] if x not in bad], mem, F.DAY1_TASKS)
                if r["点差"] != full or r["点差"] != valid:
                    rows.append(dict(入力=kind, 方式=g, 記録=cid, 記録上の点差=r["点差"], 読んだ全部から=full, 反証された物を除く=valid, 読んだ数=len(r["読んだ番号"])))
    return dict(状態=n, 読んだ全部と食い違う=sum(r["記録上の点差"] != r["読んだ全部から"] for r in rows), 反証を除いた物と食い違う=sum(r["記録上の点差"] != r["反証された物を除く"] for r in rows),
                符号まで食い違う=sum((r["記録上の点差"] > 0) != (r["反証された物を除く"] > 0) for r in rows), 行=rows)


def measure():
    return dict(検査1=measure_cross(), 検査2=measure_conflict(), 検査3=audit())


if __name__ == "__main__":
    import json
    print(json.dumps(measure(), ensure_ascii=False, indent=1, default=str))
