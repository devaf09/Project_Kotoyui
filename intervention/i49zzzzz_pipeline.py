"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #174）: 各段の実出力を次の段の入力にした一本の模擬履歴（作り物）。

段: 初日の訂正候補（130 節の reflect）→ 後報 → 後報を記録に付ける（134 節の 固有の手掛かり）→ 未確認なら一度だけ聞き返す（135 節）
   → 付いた記録に対して、後報の中身（物と動作の一言）が変更後 / 変更前のどちらに合うかで 支持 / 反証 / 未確認（131 節の判定と同じ式）
   → その結果を経験（132 節の形: 状況の文・結果・出典・時刻・点差の組）にして → 翌日の読み直しの判断（132 節の decide）。
聞き返しの答えは「どの用件か」を決めるだけ。支持 / 反証は後報の中身だけで決める（答えだけで「訂正が正しい」とはしない）。
正しい用件の番号（作成者の札）は採点にだけ使う。参照の列（札を渡す 132 節の経験）は比べの為だけに並べる。
1 つの記録に後報が 2 つ付いた時は、後報ごとに別の経験にする（合わせる規則は置かない。競合は 132 節の既存の扱いに任せる）。
手で置いた値: 作り物の記録の文・後報の文・答えの文・明示名、時刻の順（振り返り 1・後報 2・質問 3・答え 4・翌日 5）。乱数は使わない。
"""
from __future__ import annotations

import i49zzzzz_attach as A
import i49zzzzz_reflect as F
import i49zzzzz_reflect_wave as W
import i49zzzzz_reread as X
import i49zzzzz_task_reference as R

QUESTION = "どちらの用件のこと？"
T_REFLECT, T_OBSERVE, T_ASK, T_ANSWER, T_DAY2 = 1, 2, 3, 4, 5
NAMES = {"訂正_甲": "朝の荷受け", "訂正_乙": "昼の点検", "誤修正の罠": "夕方の片付け"}
RECORD_TEXT = {   # 後報を付ける為の記録の文（その用件の 2 つの独立した記録。134 節と同じ形）
    "訂正_甲": ("朝の荷受けで、どっちの作業？", "朝の荷受けは、裏口で受けた。"),
    "訂正_乙": ("昼の点検で、どっちの作業？", "昼の点検は、二階を回った。"),
    "誤修正の罠": ("夕方の片付けで、どっちの作業？", "夕方の片付けは、表で始めた。"),
}
FOLLOW_TEXT = {"訂正_甲": "朝の荷受けの件、済んだよ。", "訂正_乙": "昼の点検の件、済んだよ。", "誤修正の罠": "あの件、済んだよ。"}
CONTENT = ("変更後に合う", "変更前に合う", "両方に合う")
ANSWERS = ("夕方の片付けと答える", "昼の点検と答える", "答えが来ない", "質問の引用が返る")
CASES = {   # 誤修正の罠への後報だけを変える。他の 2 つの後報は固定（明示名・変更後に合う中身）
    "a1 答え=夕方・中身=変更前": (ANSWERS[0], CONTENT[1]),
    "a2 答え=夕方・中身=変更後": (ANSWERS[0], CONTENT[0]),
    "b2 答え=昼・中身=変更前": (ANSWERS[1], CONTENT[1]),
    "b3 答え=昼・中身=変更後": (ANSWERS[1], CONTENT[0]),
    "c1 答えなし・中身=変更前": (ANSWERS[2], CONTENT[1]),
    "c2 引用・中身=変更前": (ANSWERS[3], CONTENT[1]),
    "c3 答え=夕方・中身=両方に合う": (ANSWERS[0], CONTENT[2]),
}
TRUE_CASE = "a1 答え=夕方・中身=変更前"   # 世界の本当の事（誤修正の罠は誤更新なので、本当の後報は変更前に合う）


def _tokens(rec_before, rec_after, content):
    if content == CONTENT[0]:
        return F._np(F.OBJ[rec_after["解釈"]], "片付ける")
    if content == CONTENT[1]:
        return F._np(F.OBJ[rec_before["解釈"]], "片付ける")
    return F._np("箱", "片付ける")


def _answer(kind):
    """→ (文, 時刻, 引用か) か None。"""
    if kind == ANSWERS[0]:
        return f"{NAMES['誤修正の罠']}の方。", T_ANSWER, False
    if kind == ANSWERS[1]:
        return f"{NAMES['訂正_乙']}の方。", T_ANSWER, False
    if kind == ANSWERS[3]:
        return QUESTION, T_ANSWER, True
    return None


def verdict(rec, toks, mem):
    """付いた記録 rec に後報の中身を照らす（131 節の judge と同じ式。用件の対応は既に付けた物）。"""
    t = F._ans(F._diff([toks], mem, F.DAY1_TASKS), F.DAY1_TASKS)
    if t in R.HOLDS:
        return "未確認", "両方に合う"
    prev = rec["履歴"][-1]["前の解釈"]
    return ("支持", "変更後を支持") if t == rec["解釈"] else (("反証", "変更前を支持") if t == prev else ("未確認", "どちらでもない"))


def history(case, now=T_DAY2):
    """一本の履歴。→ dict(初日の記録, 後報の行, 経験)。各段は前の段の出力だけを読む。"""
    answer_kind, content = CASES[case]
    conv, later, gold = F.day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    changed = [cid for cid in rec1 if rec1[cid]["履歴"]]                 # 段 1 の出力: 変更した記録（未確認）
    recs = {cid: RECORD_TEXT[cid] for cid in changed}
    trace, exps = [], []
    for src in changed:                                                   # 後報は 1 記録に 1 つ届く（どれ宛かは本人に見えない）
        c = content if src == "誤修正の罠" else CONTENT[0]
        toks = _tokens(rec0[src], rec1[src], c)
        row = dict(後報=f"{src}.観測", 話者="林", 文=FOLLOW_TEXT[src], 届いた時刻=T_OBSERVE, 中身=c, 正しい記録=src)
        if T_OBSERVE > now:
            trace.append(dict(row, 付けた=None, 段="まだ届いていない"))
            continue
        got, why = A.attach2(dict(記録=recs, 照会=row["文"]), A.METHODS2[2])   # 段 2: 付ける
        row.update(初めの付け=got, 手掛かり={k: v for k, v in why.items() if v}, 質問した=False, 答え=None)
        if got is None and T_ASK <= now:                                  # 段 3: 一度だけ聞き返す
            row["質問した"] = True
            ans = _answer(answer_kind) if src == "誤修正の罠" else None
            if ans is not None:
                text, t, quote = ans
                row["答え"] = dict(文=text, 届いた時刻=t, 引用=quote)
                if t <= now and not quote:
                    got, why = A.attach2(dict(記録=recs, 照会=text), A.METHODS2[2])
                    row["答えの手掛かり"] = {k: v for k, v in why.items() if v}
        row["付けた"] = got
        if got is None:
            row.update(結果="未確認", 理由="記録に付かない")
            trace.append(row)
            continue
        v, reason = verdict(rec1[got], toks, mem)                         # 段 4: 中身で 支持 / 反証
        row.update(結果=v, 理由=reason)
        trace.append(row)
        if v in ("支持", "反証"):                                         # 段 5: 経験（未確認は入れない）
            t_ok = row["答え"]["届いた時刻"] if row["質問した"] else T_OBSERVE
            exps.append(dict(記録=got, 状況=W.SITUATION[got], 結果=v, 出典=f"{row['後報']}（{row['話者']}）", 時刻=t_ok, 点差の組=F.bucket(rec0[got]["点差"])))
    return dict(変更した記録=changed, 後報の行=trace, 経験=exps)


def measure():
    """→ dict(参照, 一本の履歴={case: dict(後報の行, 経験, 翌日)})。翌日は 132 節の day2（7 行）と同じ入力。"""
    ref = W.measure()
    out = dict(参照=dict(経験=ref["経験"], 翌日={m: r["群ごと"] for m, r in ref["方式"].items()}, 行ごと={m: r["行ごと"] for m, r in ref["方式"].items()}))
    out["一本の履歴"] = {}
    for case in CASES:
        h = history(case)
        d2 = W.measure(exps=h["経験"]) if h["経験"] else W.measure(exps=[])
        tr = h["後報の行"]
        out["一本の履歴"][case] = dict(後報の行=tr, 経験=h["経験"],
                                    正しい記録へ付いた=sum(r["付けた"] == r["正しい記録"] for r in tr), 別の記録へ付いた=sum(r["付けた"] not in (None, r["正しい記録"]) for r in tr),
                                    付かない=sum(r["付けた"] is None for r in tr), 質問回数=sum(r.get("質問した", False) for r in tr),
                                    翌日={m: r["群ごと"] for m, r in d2["方式"].items()}, 行ごと={m: r["行ごと"] for m, r in d2["方式"].items()})
    return out


if __name__ == "__main__":
    import json
    res = measure()
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
