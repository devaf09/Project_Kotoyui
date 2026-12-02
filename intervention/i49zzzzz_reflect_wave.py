"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #166）: 持ち越す経験の表し方だけを替える開発比べ（作り物、参照条件が主）。

固定する物: 読み直す一言の選び方（128 節の ④）、初日の解釈更新（130 節）、後報の判定（131 節。主の列は 参照 = 正しい用件の対応を渡す）。
経験 = 初日に変更した記録ごとに (状況の文, 支持 / 反証, 出典, 使える様に成った時刻)。未確認の記録は経験にしない。
  状況の文 = 初回に本人が実際に見た問いの文（後報・読んだ後の正解は入れない）。
翌日: 初回の点差が 0 なら、どの方式も読み直す（130 節と同じ）。それ以外は方式ごとに決める。決定に使う文は、読み直す前に見た問いの文だけ。
  持ち越しなし: 読み直さない。
  点差の組: 131 節と同じ（組ごとの 支持 > 反証 なら読み直す）。
  問いの波: 経験の状況の波（`text_key`）と今の問いの波の近さ Re(vdot)/次元 が一番大きい経験に従う（支持 = 読み直す、反証 = 読み直さない）。
  文字の二つ組: 同じく、共通の文字の二つ組の数が一番大きい経験に従う。
  対照: 問いの波で、経験と結果の対応を決定的に回す（経験 i に経験 i+1 の結果を付ける）。
先に決めた振る舞い: 一番近い経験が 2 つ以上で、支持と反証が競合したら読み直さない。一番近い点が 0 以下（波）/ 0（文字）なら「経験が遠い」として読み直さない。点差と波の合成係数は置かない。
手で置いた値: 作り物の文・語、上の競合と遠さの扱い、状況 = 問いの文だけ、波は 1024 次元・文字の二つ組。乱数は使わない。
"""
from __future__ import annotations

import i49zzzs_bind_state as SB
import i49zzzzz_reflect as F
import i49zzzzz_reread as X
import i49zzzzz_reread_context as C
import i49zzzzz_task_reference as R

METHODS = ("持ち越しなし", "点差の組", "問いの波", "文字の二つ組", "対照: 波で経験と結果の対応を回す")
SITUATION = {   # 初日の会話で、初回に本人が見た問い（作り物）
    "訂正_甲": "さっきの話の続きで、どっちの作業？",
    "訂正_乙": "さっきの続きだけど、どっちの作業？",
    "誤修正の罠": "別の話だけど、どっちの作業？",
    "決め手なし": "どっちの作業？",
    "最初から正しい": "どっちの作業？",
    "同じ一言の再提示": "どっちの作業？",
}


def experiences(world="後報が本当の事を言う", column="参照"):
    """→ [dict(記録, 状況, 結果 = 支持 / 反証, 出典, 時刻, 点差の組)]。未確認は入れない。"""
    conv, later, gold = F.day1()
    mem = X.diaries()
    rec0 = F.first_read(conv, mem, F.DAY1_TASKS)
    rec1, _, _ = F.reflect(rec0, conv, later, mem, F.DAY1_TASKS)
    by = {c["ID"]: c for c in conv}
    lid = {u["番号"]: u for u in later}
    out = []
    for cid, rec in rec1.items():
        if not rec["履歴"]:
            continue
        kind_of = "正しい更新" if rec["解釈"] == gold[cid] else "誤更新"    # どの後報が届く世界かを作るだけ
        obs = F.follow_up(cid, rec0[cid], rec, F.WORLDS[world][kind_of])
        v, why = F.judge(rec, by[cid]["発話"], lid, obs, mem, F.DAY1_TASKS, column)
        if v in ("支持", "反証"):
            out.append(dict(記録=cid, 状況=SITUATION[cid], 結果=v, 出典=f"{obs['番号']}（{obs['話者']}）", 時刻=obs["届いた時刻"], 点差の組=F.bucket(rec0[cid]["点差"])))
    return out


def day2():
    """翌日の作り物。どれも 問い・前の一言・間の一言・最後の一言（初回の点差 ±1）。前の一言は日誌で片側に強く合う。
    群（混ぜて採点しない）:
      区別できる対: 問いの文だけが違い、前の一言が今の用件（続き）/ 別件（話が変わる）。
      語が違う似た用件: 意味は同じで語が違う問い。
      語が同じで用件が違う: 「さっきの話」を含むが別件。
      限界の対: 問いも履歴も同じで、前の一言が今の用件 / 別件。決定前に見える物が同じなので、どの方式も片方しか当たらない。
    """
    A, B = F.DAY2_TASKS
    R_ = X._np("雨", "降る")
    earlier, last = X._np("皿", "洗う"), X._np("葉", "運ぶ")     # 前の一言 → 甲 +2、最後の一言 → 乙 −1
    rows = []

    def add(cid, group, q, relevant):
        us = [("木", "問い", X._ask(A), q), ("岡", "発話", earlier, None), ("岡", "発話", R_, None), ("岡", "発話", last, None)]
        rows.append(dict(ID=cid, 群=group, 問いの文=q, 発話=[u[:3] for u in us], 候補=[A, B], 正解=A if relevant else B, 前の一言が今の用件=relevant))

    add("区別_続き", "区別できる対", "さっきの話の続きで、どれの作業？", True)
    add("区別_別件", "区別できる対", "別の話だけど、どれの作業？", False)
    add("語違い_続き", "語が違う似た用件", "前の件のつづきなんだけど、どれ？", True)
    add("語違い_別件", "語が違う似た用件", "話は変わるけど、どれ？", False)
    add("語同じ_別件", "語が同じで用件が違う", "さっきの話とは別だけど、どっちの作業？", False)
    add("限界_今の用件", "限界の対", "どっちの作業？", True)
    add("限界_別件", "限界の対", "どっちの作業？", False)
    return rows


def _nearest(exps, q, how):
    if not exps:
        return None, None, []
    if how == "wave":
        qw = C.wave(q)
        sc = [C.near(C.wave(e["状況"]), qw) for e in exps]
        far = lambda v: v <= 0
    else:
        g = C.grams(q)
        sc = [float(len(C.grams(e["状況"]) & g)) for e in exps]
        far = lambda v: v == 0
    top = max(sc)
    hit = [i for i, v in enumerate(sc) if v == top]
    if far(top):
        return None, "経験が遠い", sc
    res = {exps[i]["結果"] for i in hit}
    if len(res) > 1:
        return None, "支持と反証が競合", sc
    return hit[0], None, sc


def decide(row, exps, method, mem):
    """→ dict(読み直す, 参照した経験, 理由, 点)。row の初回は 最後の一言だけ。"""
    n = len(row["発話"]) - 1
    d0 = F._diff([row["発話"][n][2]], mem, row["候補"])
    if d0 == 0:
        return dict(読み直す=True, 参照した経験=None, 理由="初回が保留", 点=None, 初回の点差=d0)
    if method == METHODS[0]:
        return dict(読み直す=False, 参照した経験=None, 理由="持ち越しなし", 点=None, 初回の点差=d0)
    if method == METHODS[1]:
        b = F.bucket(d0)
        s = sum(e["結果"] == "支持" for e in exps if e["点差の組"] == b)
        r = sum(e["結果"] == "反証" for e in exps if e["点差の組"] == b)
        return dict(読み直す=s > r, 参照した経験=[e["記録"] for e in exps if e["点差の組"] == b], 理由=f"組 {b}: 支持 {s}・反証 {r}", 点=None, 初回の点差=d0)
    if method == METHODS[4]:
        rot = [dict(e, 結果=exps[(i + 1) % len(exps)]["結果"]) for i, e in enumerate(exps)]
        i, why, sc = _nearest(rot, row["問いの文"], "wave")
        ex = rot
    else:
        i, why, sc = _nearest(exps, row["問いの文"], "wave" if method == METHODS[2] else "gram")
        ex = exps
    if i is None:
        return dict(読み直す=False, 参照した経験=None, 理由=why, 点=[round(v, 4) for v in sc], 初回の点差=d0)
    e = ex[i]
    return dict(読み直す=e["結果"] == "支持", 参照した経験=f"{e['記録']}（{e['結果']}、出典 {e['出典']}、時刻 {e['時刻']}）", 理由="一番近い経験", 点=[round(v, 4) for v in sc], 初回の点差=d0)


def measure(world="後報が本当の事を言う", column="参照", exps=None):
    """exps を渡せばそれを経験に使う（#174 の一本の履歴から）。"""
    if exps is None:
        exps = experiences(world, column)
    mem = F.day2_diaries()
    rows = day2()
    lab = lambda t, g: "保留" if t in R.HOLDS else ("当たり" if t == g else "取り違え")
    out = {}
    for m in METHODS:
        per, groups = {}, {}
        for r in rows:
            dd = decide(r, exps, m, mem)
            n = len(r["発話"]) - 1
            t0 = F._ans(dd["初回の点差"], r["候補"])
            t1, steps = t0, 0
            if dd["読み直す"]:
                j, looked = X.pick_by_content(r, mem, {n})
                steps = looked + (j is not None)
                if j is not None:
                    t1 = F._ans(F._diff([r["発話"][n][2], r["発話"][j][2]], mem, r["候補"]), r["候補"])
            a0, a1 = lab(t0, r["正解"]), lab(t1, r["正解"])
            g = groups.setdefault(r["群"], dict(当たり=0, 取り違え=0, 救った=0, 壊した=0, 不要な再読=0, 手数=0, 行=0))
            g["行"] += 1
            g["当たり"] += a1 == "当たり"
            g["取り違え"] += a1 == "取り違え"
            if dd["読み直す"]:
                g["救った"] += a0 != "当たり" and a1 == "当たり"
                g["壊した"] += a0 == "当たり" and a1 != "当たり"
                g["不要な再読"] += a0 == a1
            g["手数"] += steps
            per[r["ID"]] = dict(前=a0, 後=a1, 読み直した=dd["読み直す"], 参照した経験=dd["参照した経験"], 理由=dd["理由"], 点=dd["点"])
        out[m] = dict(群ごと=groups, 行ごと=per)
    return dict(経験=exps, 方式=out)
