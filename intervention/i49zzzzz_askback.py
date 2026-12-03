"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #172）: 未確認の時に一度だけ人に聞き返す介入（回答を得られる時の効果を測る参照試験。作り物）。

固定: 134 節の固有の手掛かり方式（`i49zzzzz_attach.attach2` の 固有の手掛かりだけ）。
未確認に成った時だけ、同じ質問「どちらの用件のこと？」を 1 回出す。比べ:
  ① 未確認のまま持ち越す。
  ② 一度確かめる・登録済みの明示名で答えが来る: 答えの文（例「午前の搬入の方。」）が届いた時刻より後に読み、同じ固有の手掛かりで付ける。
  ② 一度確かめる・答えが来ない: 未確認のまま。
同じ履歴から分岐する。確かめの行に正解の番号は渡さない（答えの文だけ）。引用（質問の再掲）・答えなしは成功の経験に数えない。
自律的な質問の生成は対象外。手で置いた値: 質問の文、明示名の表（作り物の記録の名前）、到着の時刻 2（質問は 1）。
"""
from __future__ import annotations

import i49zzzzz_attach as A

QUESTION = "どちらの用件のこと？"
NAMES = {"搬入": "午前の搬入", "返却": "午後の返却", "申請": "申請", "取消": "取り消し", "朝": "朝の見回り", "夜": "夜の見回り", "受付": "受付", "片付け": "片付け"}
T_ASK, T_ANSWER = 1, 2
BRANCHES = ("① 未確認のまま持ち越す", "② 確かめる・明示名で答えが来る", "② 確かめる・答えが来ない", "② 確かめる・質問の引用が返る")


def answer_text(row, branch):
    """模擬の相手の答え（正しい用件の明示名を言う人）。→ (文, 届いた時刻, 引用か) か None。"""
    if branch == BRANCHES[1]:
        return f"{NAMES[row['正しい記録']]}の方。", T_ANSWER, False
    if branch == BRANCHES[3]:
        return QUESTION, T_ANSWER, True
    return None


def run(row, branch, now=T_ANSWER):
    """→ dict(付けた, 質問した, 根拠, 答えを使った)。"""
    got, why = A.attach2(row, A.METHODS2[2])
    out = dict(付けた=got, 質問した=False, 根拠=why, 答えを使った=False)
    if got is not None or branch == BRANCHES[0]:
        return out
    out["質問した"] = True
    ans = answer_text(row, branch)
    if ans is None:
        return out
    text, t, quote = ans
    if t > now or quote:
        return out
    g2, why2 = A.attach2(dict(row, 照会=text), A.METHODS2[2])
    out.update(付けた=g2, 根拠=why2, 答えを使った=g2 is not None)
    return out


def measure():
    rows = A.world2()
    out = {}
    for b in BRANCHES:
        groups, per = {}, {}
        for r in rows:
            o = run(r, b)
            key = "定型句" if r["組"] == "定型句の反例" else r["照会の種類"]
            g = groups.setdefault(key, dict(正しく付いた=0, 根拠なく付いた=0, うち偶然正解=0, 未確認=0, 質問回数=0, 行=0))
            g["行"] += 1
            g["質問回数"] += o["質問した"]
            if o["付けた"] is None:
                g["未確認"] += 1
            elif key == "定型句" and not o["答えを使った"]:
                g["根拠なく付いた"] += 1                    # 手掛かりが偶然の定型句（作り物の作り）
                g["うち偶然正解"] += o["付けた"] == r["正しい記録"]
            elif o["付けた"] == r["正しい記録"]:
                g["正しく付いた"] += 1
            else:
                g["根拠なく付いた"] += 1
            per[r["ID"]] = dict(付けた=o["付けた"], 正しい=r["正しい記録"], 質問した=o["質問した"], 答えを使った=o["答えを使った"])
        out[b] = dict(群ごと=groups, 行ごと=per)
    return out
