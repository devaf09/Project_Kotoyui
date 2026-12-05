"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #361）: 両方に通る版で波が断定した会話に、既存の聞き返し部品（135 節 `i49zzzzz_askback`）を繋ぎ、
「どちらの用件のこと？」を一度尋ねた後、利用者が一方の作業名を言えばその用件に戻れるかを、短い会話例で確かめる（179 節、既読資料の会話例）。

選ぶ会話: 会話の表の固定順で、両方に通る版（正解 = 特定不能）の最初の 1 件。同じ作りで両方に通る版の全部も並べる（数だけ）。
波の答え: 178 節の `i49zzzzz_p0b34.wave_answer`（日誌ごと・重ねた記憶）をそのまま使う。
聞き返し部品への渡し方（新しい対応表・規則は作らない）:
  記録 = {候補の作業: (元の問い, 記録の文)}。元の問い = その作業の名前が出る最初の「？」の発話（無ければ名前が出る最初の発話）。
  記録の文 = その作業の日誌の本文を、日誌の表の順に繋いだ 1 つの文（135 節の「もう 1 つの記録」の場所に置く）。
  照会 = 最後の発話の中身。`attach2`（固有の手掛かりだけ）で付かなければ、部品の条件どおり質問 `QUESTION` を出す（聞き返しの開始は部品が決めた）。
  付いた時は、聞き返しの開始を人が指定した扱いで質問を出し、「聞き返した後の復帰だけを確認」と記録する。
人が用意した台詞（測る前に固定）: 利用者の答え = 「〈作業名〉の方。」を、候補の 2 つの作業それぞれで 1 通りずつ。135 節の答えの文と同じ形で、名前は候補の名前そのもの。
戻れたか = 答えの文を照会として、同じ `attach2` で付けた作業が、答えで名指しした作業と同じか。
`askback.run` は答えの名前を 135 節の作り物の明示名の表（NAMES）から引くので、ここでは使わず、同じ手順（attach2 → QUESTION → 答えの文を attach2）を外から順に呼ぶ。
乱数なし。リポジトリに出すのは数・ID・名札（作業1 = 候補の並びの最初）だけ。文は別のファイル（掲示板用）に出す。
"""
from __future__ import annotations

import i49zzzzz_askback as K
import i49zzzzz_attach as A
import i49zzzzz_p0b34 as B
import i49zzzzz_task_reference as R

CUE = A.METHODS2[2]


def answer_line(task):
    return f"{task}の方。"


def first_question(row, task):
    us = [b for _, b, _ in row["発話"]]
    for u in us:
        if task in u and ("？" in u or "?" in u):
            return u
    for u in us:
        if task in u:
            return u
    return ""


def records(row, logs):
    out = {}
    for c in row["候補"]:
        out[c] = (first_question(row, c), "".join(x["本文"] for x in logs if x["作業"] == c))
    return out


def talk(row, logs, tw=None):
    """→ dict（実際の出力と人の台詞を分けた 1 会話の流れ）。名前・文はそのまま入る（掲示板用）。"""
    tw = tw or B.task_waves(logs)
    cands = list(row["候補"])
    reply = row["発話"][-1][1]
    waves = {how: B.wave_answer(reply, cands, tw, how)[0] for how in B.WAVES}
    rec = records(row, logs)
    first, why = A.attach2(dict(記録=rec, 照会=reply), CUE)
    started_by = "部品" if first is None else "人の指定"
    turns = []
    for task in cands:
        text = answer_line(task)
        got, cue = A.attach2(dict(記録=rec, 照会=text), CUE)
        turns.append(dict(人の台詞=text, 名指し=task, 部品が付けた作業=got, 戻れた=(got == task), 手掛かり=cue[task] if task in cue else []))
    return dict(ID=row["ID"], 候補=cands, 元の問い={c: rec[c][0] for c in cands}, 最後の発話=row["発話"][-1], 波の答え=waves,
                最初の付け=first, 最初の手掛かり=why, 聞き返しの開始=started_by, 質問=K.QUESTION, 答え=turns)


def label(t):
    """名前を名札に替えた形（リポジトリ用）。"""
    tag = {c: f"作業{i + 1}" for i, c in enumerate(t["候補"])}
    tag[B.HOLD] = B.HOLD
    tag[None] = "未確認"
    return dict(ID=t["ID"], 波の答え={h: tag[a] for h, a in t["波の答え"].items()}, 最初の付け=tag[t["最初の付け"]],
                聞き返しの開始=t["聞き返しの開始"],
                記録="聞き返した後の復帰だけを確認" if t["聞き返しの開始"] == "人の指定" else "聞き返しの開始から確認",
                元の問いが見つかった=[bool(t["元の問い"][c]) for c in t["候補"]],
                答え=[dict(名指し=tag[x["名指し"]], 部品が付けた作業=tag[x["部品が付けた作業"]], 戻れた=x["戻れた"], 手掛かりの数=len(x["手掛かり"]))
                    for x in t["答え"]])


def measure(rows, logs):
    tw = B.task_waves(logs)
    both = [r for r in rows if r["正解対象"] == R.UNDECIDABLE]
    talks = [talk(r, logs, tw) for r in both]
    lab = [label(t) for t in talks]
    agg = dict(会話=len(lab), 部品が聞き返しを始めた=sum(x["聞き返しの開始"] == "部品" for x in lab),
               答え=sum(len(x["答え"]) for x in lab), 戻れた=sum(y["戻れた"] for x in lab for y in x["答え"]),
               両方の答えで戻れた会話=sum(all(y["戻れた"] for y in x["答え"]) for x in lab))
    return dict(最初の1件=lab[0] if lab else None, 両方に通る版の全部=dict(集計=agg, 行ごと=lab)), (talks[0] if talks else None)


# 掲示板 #364: 同じ条件のまま、意味に差の有る版（正解が一方の作業）に当てて、余計な聞き返しを数える（180 節）。
FIRST = ("正しい用件に直接付いた", "別の用件に付いた", "聞き返した")


def first_touch(row, logs):
    """最後の返事を部品で照らした最初の一手だけ。→ (FIRST の一つ, 付けた作業 か None, 手掛かり)。"""
    rec = records(row, logs)
    got, why = A.attach2(dict(記録=rec, 照会=row["発話"][-1][1]), CUE)
    if got is None:
        return FIRST[2], got, why
    return (FIRST[0] if got == row["正解対象"] else FIRST[1]), got, why


def measure_clear(rows, logs, show=()):
    """→ (名札だけの数, show の ID の文入りの短い記録)。"""
    tw = B.task_waves(logs)
    clear = [r for r in rows if r["正解対象"] != R.UNDECIDABLE]
    per, notes = [], []
    for r in clear:
        kind, got, why = first_touch(r, logs)
        tag = {c: f"作業{i + 1}" for i, c in enumerate(r["候補"])}
        tag[None] = "未確認"
        waves = {how: B.wave_answer(r["発話"][-1][1], list(r["候補"]), tw, how)[0] for how in B.WAVES}
        per.append(dict(ID=r["ID"], 最初の一手=kind, 付けた作業=tag[got], 正解=tag[r["正解対象"]],
                        手掛かりの数={tag[c]: len(why[c]) for c in r["候補"]}))
        if r["ID"] in show:
            notes.append(dict(ID=r["ID"], 候補=list(r["候補"]), 正解=r["正解対象"], 最後の発話=r["発話"][-1][1], 波の答え=waves,
                              最初の一手=kind, 付けた作業=got, 手掛かり={c: why[c] for c in r["候補"]},
                              出力=(K.QUESTION if got is None else got)))
    agg = {k: sum(x["最初の一手"] == k for x in per) for k in FIRST}
    return dict(会話=len(per), 集計=agg, 行ごと=per), notes


# 掲示板 #370: 質問の直後に、作業名を言わない返事を同じ状態から 1 つずつ渡す（182 節）。
STOP = "未確認のまま止まる（質問は一度だけなので、同じ質問は出さない）"


def replies_after_ask(row, logs, texts):
    """各文を、聞き返した直後の同じ状態から照会として 1 回だけ照らす。→ [dict(人の台詞, 部品が付けた作業, 手掛かり, 次の出力)]。"""
    rec = records(row, logs)
    out = []
    for text in texts:
        got, cue = A.attach2(dict(記録=rec, 照会=text), CUE)
        out.append(dict(人の台詞=text, 部品が付けた作業=got, 手掛かり={c: cue[c] for c in row["候補"]},
                        次の出力=(got if got is not None else STOP), 質問を再び出した=False))
    return out
