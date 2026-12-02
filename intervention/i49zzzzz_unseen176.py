"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #176、固定点 = #177）: 別の書き手の新しい 2 組の二日分で、136 節の一本の履歴を一度だけ数える（未見の確認、作り物）。

固定（#177）: 段は 136 節（固有の手掛かり → 未確認なら一度だけ聞き返す → 131 節の式で中身から 支持 / 反証 / 未確認 → 133 節の decide）。時刻 1〜5。
中身の語の並び・日誌は 130・133 節の物を流用（P = 訂正_乙 と同じ語の並び = 正しい訂正、Q = 誤修正の罠 と同じ = 誤った訂正）。
文（初日の問い・記録・後報・答え・翌日の問い）は別の書き手が書いた（日誌・採点・既存の文を見せず、指定だけを渡した）。
条件: (1) Q の答えが正しい付け先を明示する / (2a) 引用が返る / (2b) 答えなし。同じ履歴から分ける。
比べ: 振り返りなし / 過去の訂正だけ（経験を持ち越さない）/ 経験を持ち越す（問いの波・文字の二つ組）。
正しい記録・支持か反証か・再読が要ったかは採点側だけ（GOLD_*）。
"""
from __future__ import annotations

import copy

import i49zzzzz_attach as A
import i49zzzzz_pipeline as P
import i49zzzzz_reflect as F
import i49zzzzz_reflect_wave as W
import i49zzzzz_reread as X
import i49zzzzz_task_reference as R

WRITER = {   # 別の書き手の文（2026-12-02 16:18、そのまま。測定後に直さない）
    "組1": {"物": "脚立", "P_名前": "倉庫棚卸", "Q_名前": "照明交換", "P_問い": "その流れで聞くけど、倉庫棚卸は上段と下段どっちの作業？", "P_記録": "倉庫棚卸では脚立を三段目まで使う。",
            "Q_問い": "ところで、照明交換の脚立は会議室と廊下どっちの作業？", "Q_記録": "照明交換は脚立を借りて天井灯を替える。", "P_後報": "倉庫棚卸、無事に片付きました。",
            "Q_後報": "例のやつ、さっき済ませておきました。", "Q_答え": "照明交換のほうです。", "翌日_続き": "昨日やりかけた分、今日は上段と下段どっちから？",
            "翌日_同名別件": "脚立の件で新しく頼まれたんだけど、外壁と看板どっち？"},
    "組2": {"物": "台車", "P_名前": "荷受け搬入", "Q_名前": "書類廃棄", "P_問い": "今の件に戻ると、荷受け搬入の台車は一階と二階どっちの作業？", "P_記録": "荷受け搬入には大きい台車を一台使う。",
            "Q_問い": "まったく別件で、書類廃棄の台車は今日と明日どっちの作業？", "Q_記録": "書類廃棄で古い箱を台車で運び出す。", "P_後報": "荷受け搬入、全部済みました。",
            "Q_後報": "頼まれてたあれ、片付いたよ。", "Q_答え": "書類廃棄の件です。", "翌日_続き": "昨日の段取りを引き継ぐ形で、残りは午前と午後どっち？",
            "翌日_同名別件": "台車について今回は新規の相談で、修理と買い替えどっち？"},
}
TEMPLATE = {"P": "訂正_乙", "Q": "誤修正の罠"}
CONDITIONS = ("(1) 明示の答え", "(2a) 引用が返る", "(2b) 答えなし")
COMPARE = ("振り返りなし", "過去の訂正だけ", "経験を持ち越す・問いの波", "経験を持ち越す・文字の二つ組")


def _rename(x, old, new):
    if isinstance(x, str):
        return x.replace(old, new)
    if isinstance(x, list):
        return [_rename(v, old, new) for v in x]
    if isinstance(x, tuple):
        return tuple(_rename(v, old, new) for v in x)
    if isinstance(x, dict):
        return {k: _rename(v, old, new) for k, v in x.items()}
    return x


def day1():
    """→ (会話, 後の発話, 採点用の正解の解釈, 記録の文 {記録: (問い, 記録)}, 後報 {記録: 文})。"""
    conv0, later0, gold0 = F.day1()
    conv, later, gold, texts, follow = [], [], {}, {}, {}
    for s, w in WRITER.items():
        for k, tid in TEMPLATE.items():
            cid = f"{s}_{k}"
            conv += [_rename(copy.deepcopy(c), tid, cid) for c in conv0 if c["ID"] == tid]
            later += [_rename(copy.deepcopy(u), tid, cid) for u in later0 if u["返事先"] == tid]
            gold[cid] = gold0[tid]
            texts[cid] = (w[f"{k}_問い"], w[f"{k}_記録"])
            follow[cid] = w[f"{k}_後報"]
    return conv, later, gold, texts, follow


GOLD_CONTENT = {"P": P.CONTENT[0], "Q": P.CONTENT[1]}      # 本当の世界: P の訂正は正しい（変更後に合う）、Q は誤り（変更前に合う）


def history(cond, now=P.T_DAY2):
    conv, later, gold, texts, follow = day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, steps = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    changed = [c for c in rec1 if rec1[c]["履歴"]]
    recs = {c: texts[c] for c in changed}
    trace, exps = [], []
    for src in changed:
        kind = src.split("_")[1]
        toks = P._tokens(rec0[src], rec1[src], GOLD_CONTENT[kind])
        row = dict(後報=f"{src}.観測", 文=follow[src], 正しい記録=src, 質問した=False, 答え=None)
        got, why = A.attach2(dict(記録=recs, 照会=follow[src]), A.METHODS2[2])
        row["初めの付け"] = got
        row["手掛かり"] = {k: v for k, v in why.items() if v}
        if got is None and P.T_ASK <= now:
            row["質問した"] = True
            s = src.split("_")[0]
            ans = None
            if kind == "Q" and cond == CONDITIONS[0]:
                ans = (WRITER[s]["Q_答え"], P.T_ANSWER, False)
            elif kind == "Q" and cond == CONDITIONS[1]:
                ans = (P.QUESTION, P.T_ANSWER, True)
            if ans is not None:
                row["答え"] = ans[0]
                if ans[1] <= now and not ans[2]:
                    got, why = A.attach2(dict(記録=recs, 照会=ans[0]), A.METHODS2[2])
                    row["答えの手掛かり"] = {k: v for k, v in why.items() if v}
        row["付けた"] = got
        if got is None:
            row.update(結果="未確認", 理由="記録に付かない")
        else:
            v, reason = P.verdict(rec1[got], toks, mem)
            row.update(結果=v, 理由=reason)
            if v in ("支持", "反証"):
                t_ok = P.T_ANSWER if row["質問した"] else P.T_OBSERVE
                exps.append(dict(記録=got, 状況=texts[got][0], 結果=v, 出典=f"{row['後報']}（林）", 時刻=t_ok, 点差の組=F.bucket(rec0[got]["点差"])))
        trace.append(row)
    return dict(rec0=rec0, rec1=rec1, gold=gold, 振り返りの手数=steps, 後報の行=trace, 経験=exps)


def day2():
    """翌日 4 行（組ごとに 続き / 同名別件）。語の並びは 133 節と同じ（前の一言 → 甲 +2、最後の一言 → 乙 −1）。"""
    base = W.day2()[0]
    rows = []
    for s, w in WRITER.items():
        for key, relevant in (("翌日_続き", True), ("翌日_同名別件", False)):
            r = copy.deepcopy(base)
            r.update(ID=f"{s}_{key}", 群=key, 問いの文=w[key], 正解=r["候補"][0] if relevant else r["候補"][1], 前の一言が今の用件=relevant)
            rows.append(r)
    return rows


def _day2_run(exps, method):
    mem = F.day2_diaries()
    lab = lambda t, g: "保留" if t in R.HOLDS else ("当たり" if t == g else "取り違え")
    tot = dict(当たり=0, 取り違え=0, 救った=0, 壊した=0, 不要な再読=0, 手数=0, 行=0)
    per = {}
    for r in day2():
        dd = W.decide(r, exps, method, mem)
        n = len(r["発話"]) - 1
        t0 = F._ans(dd["初回の点差"], r["候補"])
        t1, steps = t0, 0
        if dd["読み直す"]:
            j, looked = X.pick_by_content(r, mem, {n})
            steps = looked + (j is not None)
            if j is not None:
                t1 = F._ans(F._diff([r["発話"][n][2], r["発話"][j][2]], mem, r["候補"]), r["候補"])
        a0, a1 = lab(t0, r["正解"]), lab(t1, r["正解"])
        tot["行"] += 1
        tot["当たり"] += a1 == "当たり"
        tot["取り違え"] += a1 == "取り違え"
        if dd["読み直す"]:
            tot["救った"] += a0 != "当たり" and a1 == "当たり"
            tot["壊した"] += a0 == "当たり" and a1 != "当たり"
            tot["不要な再読"] += a0 == a1
        tot["手数"] += steps
        per[r["ID"]] = dict(前=a0, 後=a1, 読み直した=dd["読み直す"], 参照した経験=dd["参照した経験"], 理由=dd["理由"], 点=dd["点"],
                            再読が要った=r["前の一言が今の用件"])
    return tot, per


def measure():
    out = {}
    for cond in CONDITIONS:
        h = history(cond)
        gold, rec0, rec1 = h["gold"], h["rec0"], h["rec1"]
        tr = h["後報の行"]
        res = {}
        for cmp in COMPARE:
            rec = rec0 if cmp == COMPARE[0] else rec1
            d1 = dict(正しい解釈=sum(rec[c]["解釈"] == gold[c] for c in rec), 記録=len(rec), 正しい訂正=sum(rec0[c]["解釈"] != gold[c] and rec[c]["解釈"] == gold[c] for c in rec),
                      誤修正=sum(rec0[c]["解釈"] == gold[c] and rec[c]["解釈"] != gold[c] for c in rec))
            if cmp == COMPARE[0]:
                d1.update(正しい付与=0, 誤付与=0, 未確認=0, 誤修正を成功にした=0, 質問=0, 後報=0)
                exps = []
            else:
                d1.update(正しい付与=sum(r["付けた"] == r["正しい記録"] for r in tr), 誤付与=sum(r["付けた"] not in (None, r["正しい記録"]) for r in tr),
                          未確認=sum(r["付けた"] is None for r in tr), 質問=sum(r["質問した"] for r in tr), 後報=len(tr),
                          誤修正を成功にした=sum(e["結果"] == "支持" and rec1[e["記録"]]["解釈"] != gold[e["記録"]] for e in h["経験"]))
                exps = h["経験"] if cmp.startswith("経験") else []
            method = W.METHODS[0] if not cmp.startswith("経験") else (W.METHODS[2] if cmp.endswith("問いの波") else W.METHODS[3])
            tot, per = _day2_run(exps, method)
            res[cmp] = dict(初日=d1, 翌日=tot, 翌日の行ごと=per)
        out[cond] = dict(後報の行=tr, 経験=[dict(記録=e["記録"], 結果=e["結果"], 出典=e["出典"], 時刻=e["時刻"]) for e in h["経験"]], 比べ=res)
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(measure(), ensure_ascii=False, indent=1, default=str))
