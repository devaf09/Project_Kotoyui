"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #393）: 185 節の保存済みの初期選択（波・日誌ごと）を出発点に、既存の休止中の振り返り（130 節 `i49zzzzz_reflect.reflect`）へ
後報なし・元の返事の引用・新しい一言 を渡し、対象に選ばれたか、読み直し前後の用件と点差、正答の誤修正を記録する（187 節、既読資料の小さな対照）。

既存の入口で渡せる物（新しい接続は作らない）:
  記録 = {会話: dict(解釈, 点差, 読んだ番号, 出典の話者, 履歴)}。解釈 = 185 節の波・日誌ごとの選択、点差 = その差（組の境に使うだけ）。
  会話 = 聞き返し直後の返事 1 つ（読んだ番号に入れる）。
  後の発話 = dict(番号, 話者, 語の並び, 返事先, 引用元)。返事先（どの記録に結ぶか）は試験側が与える（130 節と同じ）。
  再判定は reflect の中の日誌読み（物と動作と組の和、読んだ発話と足した発話の和）。波は更新しない。
自力の結び付け（別に記録し、混ぜない）: 既存の部品で後の発話から用件を選べるのは 135 節の `attach2`（固有の手掛かり）だけ。
  これは用件（作業）を選ぶ物で、どの記録（会話）への発話かは選ばない。
乱数なし。リポジトリに出すのは名札と数だけ。
"""
from __future__ import annotations

import i49zzzzz_attach as A
import i49zzzzz_p0b35 as P
import i49zzzzz_reflect as F
import i49zzzzz_task_reference as R

LATER = ("A 後報なし", "B 元の返事の引用だけ", "C 新しい一言")
HOLD = "保留"


def case(row, logs, mem, answer, initial, kind, new_line=None, new_speaker=None):
    """answer = (文, 語の並び)、initial = (作業, 差)、new_line = (文, 語の並び)。→ 文入りの dict。"""
    cands = tuple(row["候補"])
    who = row["発話"][-1][0]
    cid = row["ID"]
    num = f"{cid}.答"
    conv = [dict(ID=cid, 発話=[(num, who, answer[1])])]
    rec = {cid: dict(解釈=initial[0], 点差=initial[1], 読んだ番号=[num], 出典の話者=[who], 履歴=[])}
    later, self_link = [], None
    if kind == LATER[1]:
        later = [dict(番号=f"{cid}.後", 話者=who, 語の並び=answer[1], 返事先=cid, 引用元=num)]
        self_link = answer[0]
    elif kind == LATER[2]:
        later = [dict(番号=f"{cid}.後", 話者=new_speaker, 語の並び=new_line[1], 返事先=cid, 引用元=None)]
        self_link = new_line[0]
    new, _, steps = F.reflect(rec, conv, later, mem, cands)
    after = new[cid]
    added = [n for n in after["読んだ番号"] if n not in rec[cid]["読んだ番号"]]
    before_diary = F._diff([answer[1]], mem, cands)
    got = None
    if self_link is not None:
        g, _ = A.attach2(dict(記録=P.records(row, logs), 照会=self_link), P.CUE)
        got = HOLD if g is None else g
    return dict(後報=kind, 対象に選ばれた=steps > 0, 足した発話=len(added), 前の用件=initial[0], 前の差_波=initial[1],
                読み直す前の日誌の点差=before_diary, 後の用件=(HOLD if after["解釈"] in R.HOLDS else after["解釈"]),
                後の点差_日誌=after["点差"], 解釈が変わった=after["解釈"] != initial[0], 自力の結び付け_用件=got)


def label(x, cands, gold):
    tag = {c: f"作業{i + 1}" for i, c in enumerate(cands)}
    tag[HOLD] = HOLD
    tag[None] = None
    y = dict(x, 前の用件=tag[x["前の用件"]], 後の用件=tag[x["後の用件"]], 自力の結び付け_用件=tag[x["自力の結び付け_用件"]])
    y["正答の誤修正"] = x["前の用件"] == gold and x["後の用件"] != gold
    y["誤りを直した"] = x["前の用件"] != gold and x["後の用件"] == gold
    return y
