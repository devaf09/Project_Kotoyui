"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #373）: 182 節の聞き返し直後の 3 つの返事を、既存の三つの読み方に同じ候補・同じ日誌で渡し、選んだ用件か保留かを横に並べる（183 節、既読資料の会話例）。

読み方（どれも中身を変えずに呼ぶ。重み・語彙・接続の変更は無い）:
  日誌照合: 117・118 節の `i49zzzzz_demo_log.read`（自動 = 日誌の本文から取った鍵、種類 = 物と動作と組の和）。返事の語の並びは GiNZA の解析（道具の側）。点差 0 は保留。
  波・日誌ごと / 波・重ねた記憶: 178 節の `i49zzzzz_p0b34.wave_answer`（float32 で完全に同点の時だけ保留）。
  参考: 179・182 節の部品（`attach2` の固有の手掛かり。付かなければ未確認）。
人の読み（#370・#373）は採点にだけ使い、入力には入れない。
乱数なし。リポジトリに出すのは名札（作業1 = 候補の並びの最初）と数だけ。
"""
from __future__ import annotations

import i49zzzzz_attach as A
import i49zzzzz_demo_log as D
import i49zzzzz_p0b34 as B
import i49zzzzz_p0b35 as P
import i49zzzzz_task_reference as R

KIND = "物と動作と組の和"
READERS = ("日誌照合", B.WAVES[0], B.WAVES[1], "参考・固有の手掛かり")
HOLD = "保留"


def journal_memory(entries):
    return D.memory(entries)


def read_all(row, logs, mem, text, toks, raw=None):
    """→ {読み方: (選んだ作業 か 保留, 点の差 か None)}。row は候補・発話・記録の元（179 節と同じ会話）。
    raw に dict を渡すと、候補ごとの生の点（日誌照合の点、波の近さ、固有の手掛かりの数）を {読み方: [候補 1 の点, 候補 2 の点]} で入れる（#380）。"""
    cands = list(row["候補"])
    raw = {} if raw is None else raw
    t, d, _ = D.read(dict(row, 発話=[("", text, toks)]), mem, KIND)
    out = {READERS[0]: (HOLD if t == R.UNDECIDABLE else t, d)}
    rk = D.keys(toks)
    raw[READERS[0]] = [D.points(rk, mem, c, KIND) for c in cands]
    tw = B.task_waves(logs)
    for how in B.WAVES:
        a, sc = B.wave_answer(text, cands, tw, how)
        out[how] = (a, round(sc[cands[0]] - sc[cands[1]], 4))
        raw[how] = [round(sc[c], 4) for c in cands]
    got, cue = A.attach2(dict(記録=P.records(row, logs), 照会=text), P.CUE)
    out[READERS[3]] = (HOLD if got is None else got, None)
    raw[READERS[3]] = [len(cue[c]) for c in cands]
    return out


def grade(ans, want):
    """want = 人の読み（作業 か 保留）。→ 戻れた / 別の用件 / 保留した / 余分な断定 / 正しく保留。"""
    if want == HOLD:
        return "正しく保留" if ans == HOLD else "余分な断定"
    if ans == HOLD:
        return "保留した"
    return "戻れた" if ans == want else "別の用件"


def measure(row, logs, mem, answers, wants):
    """answers = [(文, 語の並び)]、wants = 人の読み（作業 か 保留）。→ (名札の表, 文入りの表)。"""
    tag = {c: f"作業{i + 1}" for i, c in enumerate(row["候補"])}
    tag[HOLD] = HOLD
    lab, raw = [], []
    for k, ((text, toks), want) in enumerate(zip(answers, wants), 1):
        pts = {}
        got = read_all(row, logs, mem, text, toks, pts)
        lab.append(dict(番号=k, 人の読み=tag[want], **{r: dict(答え=tag[a], 差=d, 採点=grade(a, want), 点=pts[r]) for r, (a, d) in got.items()}))
        raw.append(dict(番号=k, 人の台詞=text, 人の読み=want, 分かち=[f"{t[5]}/{t[1]}/{t[2]}" for t in toks],
                        **{r: dict(答え=a, 差=d) for r, (a, d) in got.items()},
                        日誌の一致={c: D.matched(dict(発話=[("", text, toks)]), mem, c) for c in row["候補"]}))
    return dict(ID=row["ID"], 答え=lab), dict(ID=row["ID"], 候補=list(row["候補"]), 答え=raw)
