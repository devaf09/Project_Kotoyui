"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #358）: 117・118 節の同じ日誌・候補・会話で、既存の文の波（`i49zzzzz_reread_context` の wave・near。
文字の二つ組の波の和の位相、1024 次元、complex64）で返事と日誌を比べた答えを、保存済みの従来方式（日誌の本文・物と動作と組の和）の答えと並べる（178 節、既読資料の小さな比較）。

波の読み方（2 つ。どちらも既存の wave・near をそのまま使う。新しい重み・境目は置かない）:
  日誌ごと: 候補の作業ごとに、その作業の日誌の本文の波と、返事（最終発話の中身）の波の近さを取り、一番大きい値をその作業の点にする。
  重ねた記憶: 候補の作業ごとに、日誌の本文の波を足して位相だけにした波（`text_key` と同じ作り方）を記憶とし、返事の波との近さを点にする。
  点の大きい作業を答える。2 つの点が float32 でちょうど等しい時だけ保留（差の幅は置かない。135 節以降と同じ）。
従来方式: 保存済みの根拠の表の「選んだ作業」（空 = 保留）を、計算し直さずに使う。
採点（出力を固めた後）: 正解 = 場面の表の最終返答の対象。両方に通る版は特定不能で、保留が正しい。
乱数なし。出すのは数・ID・種類・点だけ（文はリポジトリに入れない）。
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import i49zzzzz_reread_context as C
import i49zzzzz_task_reference as R

WAVES = ("波・日誌ごと", "波・重ねた記憶")
HOLD = "保留"


def task_waves(logs):
    """logs = [dict(作業, 本文)] → {作業: [波]}。"""
    out = {}
    for x in logs:
        out.setdefault(x["作業"], []).append(C.wave(x["本文"]))
    return out


def memory(ws):
    acc = np.sum(np.stack(ws), axis=0)
    return np.exp(1j * np.angle(acc)).astype(np.complex64)


def wave_answer(reply, cands, tw, how):
    q = C.wave(reply)
    if how == WAVES[0]:
        sc = {c: max(C.near(w, q) for w in tw[c]) for c in cands}
    else:
        sc = {c: C.near(memory(tw[c]), q) for c in cands}
    sc = {c: float(np.float32(v)) for c, v in sc.items()}
    a, b = cands
    if sc[a] == sc[b]:
        return HOLD, sc
    return (a if sc[a] > sc[b] else b), sc


def grade(ans, gold):
    if gold == R.UNDECIDABLE:
        return "保留できた" if ans == HOLD else "断定"
    if ans == HOLD:
        return "保留"
    return "当たり" if ans == gold else "誤対象"


def side_of(r):
    return "両方に通る版" if r["正解対象"] == R.UNDECIDABLE else "意味に差の有る版"


def measure(rows, chosen, logs):
    """rows = 読み込んだ会話（ID・候補・発話・正解対象）。chosen = {ID: 従来方式が選んだ作業（空 = 保留）}。logs = 日誌の行。"""
    tw = task_waves(logs)
    per = []
    for r in rows:
        reply = r["発話"][-1][1]
        old = chosen[r["ID"]] or HOLD
        x = dict(ID=r["ID"], 欄=side_of(r), 従来=grade(old, r["正解対象"]))
        for how in WAVES:
            ans, sc = wave_answer(reply, list(r["候補"]), tw, how)
            gold = r["正解対象"]
            diff = None if gold == R.UNDECIDABLE else round(sc[gold] - max(v for c, v in sc.items() if c != gold), 4)
            x[how] = dict(採点=grade(ans, gold), 従来と同じ答え=(ans == old), 正解の側の点差=diff,
                         点差の大きさ=round(abs(sc[r["候補"][0]] - sc[r["候補"][1]]), 4))
        per.append(x)
    out = {}
    for side in ("意味に差の有る版", "両方に通る版"):
        xs = [x for x in per if x["欄"] == side]
        out[side] = dict(会話=len(xs), 従来=dict(sorted(Counter(x["従来"] for x in xs).items())))
        for how in WAVES:
            out[side][how] = dict(
                採点=dict(sorted(Counter(x[how]["採点"] for x in xs).items())),
                従来からの移り=dict(sorted(Counter(f"{x['従来']} → {x[how]['採点']}" for x in xs).items())),
                点差の大きさ=sorted(x[how]["点差の大きさ"] for x in xs))
    return dict(集計=out, 行ごと=per)
