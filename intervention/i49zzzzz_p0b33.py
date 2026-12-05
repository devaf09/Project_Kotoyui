"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #351）: run153・run154 の対の会話で、114 節の板の答えと、保存済みの日誌の答え（117・118 節の主 = 日誌の本文・物と動作と組の和）を
例ごとに並べ、一致・対立・片方保留・両方保留に分ける（177 節、既読資料の開発診断）。

板: `i49zzzzz_writer_reference.board_run` を中身を替えずに当てる。版は 主（決め手が無ければ保留）と 一番新しい問い。
板の答えの種類: 名前（板が決めた）/ 特定不能（問いは開いたが決まらない）/ 手掛かり無し（開いた問いが無いか、残りが無い）。開いた問いの数と絞りも残す。
日誌: 保存済みの根拠の表（evidence）の「選んだ作業」をそのまま使う（空 = 保留）。日誌の読みは計算し直さない。
分け: 両方が名前で同じ = 一致、両方が名前で違う = 対立、片方だけ名前 = 片方保留（板だけ / 日誌だけ）、両方とも名前で無い = 両方保留。
正解（場面の表の最終返答の対象。両方に通る版は特定不能）は、分けた後に、対立と片方保留でどちらが正しかったかを数える時だけ使う。
乱数なし。重み・優先順位は置かない。出すのは数と ID と種類だけ（文はリポジトリに入れない）。
"""
from __future__ import annotations

from collections import Counter

import i49zzzzz_task_reference as R
import i49zzzzz_writer_reference as W

BOARDS = {"主の板": W.BOARD_HOLD, "板・一番新しい問い": W.BOARD}
KINDS = ("一致", "対立", "片方保留・板だけ答えた", "片方保留・日誌だけ答えた", "両方保留")


def board_answer(row, name):
    b = W.board_run(row, **W.BOARDS[BOARDS[name]])
    t = b["対象"]
    kind = "名前" if t not in R.HOLDS else t
    return dict(答え=t, 種類=kind, 開いた=len(b["開いた"]), 残り=len(b["残り"]), 絞り=b["絞り"])


def kind_of(board, log):
    bn, ln = board not in R.HOLDS, bool(log)
    if bn and ln:
        return KINDS[0] if board == log else KINDS[1]
    if bn:
        return KINDS[2]
    if ln:
        return KINDS[3]
    return KINDS[4]


def side_of(r):
    return "両方に通る版" if r["正解対象"] == R.UNDECIDABLE else "意味に差の有る版"


def measure(rows, chosen):
    """rows = 読み込んだ会話（ID・候補・発話・正解対象。読み込み順 = 固定順）。chosen = {ID: 日誌が選んだ作業（空 = 保留）}。"""
    out, per = {}, []
    for r in rows:
        log = chosen[r["ID"]]
        x = dict(ID=r["ID"], 欄=side_of(r), 日誌=("名前" if log else "保留"))
        for name in BOARDS:
            b = board_answer(r, name)
            k = kind_of(b["答え"], log)
            right = None
            if k == KINDS[1]:
                right = "板" if b["答え"] == r["正解対象"] else ("日誌" if log == r["正解対象"] else "どちらでもない")
            elif k in KINDS[2:4] and r["正解対象"] != R.UNDECIDABLE:
                ans = b["答え"] if k == KINDS[2] else log
                right = "当たり" if ans == r["正解対象"] else "誤対象"
            x[name] = dict(板=b["種類"], 開いた=b["開いた"], 残り=b["残り"], 絞り=b["絞り"], 分け=k, 正しかった側=right)
        per.append(x)
    for name in BOARDS:
        out[name] = {}
        for side in ("意味に差の有る版", "両方に通る版"):
            xs = [x for x in per if x["欄"] == side]
            out[name][side] = dict(
                会話=len(xs),
                分け={k: sum(x[name]["分け"] == k for x in xs) for k in KINDS},
                板の種類=dict(sorted(Counter(x[name]["板"] for x in xs).items())),
                開いた問いの数=dict(sorted(Counter(x[name]["開いた"] for x in xs).items())),
                絞り=dict(sorted(Counter(x[name]["絞り"] for x in xs).items())),
                対立で正しかった側=dict(sorted(Counter(x[name]["正しかった側"] for x in xs if x[name]["分け"] == KINDS[1]).items())),
                片方保留で答えた側の当否={k: dict(sorted(Counter(x[name]["正しかった側"] for x in xs if x[name]["分け"] == k).items())) for k in KINDS[2:4]})
        first = [x["ID"] for x in per if x[name]["分け"] == KINDS[1]]
        out[name]["最初の対立"] = first[0] if first else None
    return dict(読み方=out, 行ごと=per)
