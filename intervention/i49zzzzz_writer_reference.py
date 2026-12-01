"""I49zzzzz 段 2: 別の書き手の会話で、相づち・割り込みを挟んでも対象を受け渡せるか（run149。研究担当の案と場面の指定 = 掲示板 #85。未確定の試し）。

会話は、場面の指定（カード）と依頼文だけを渡した別の書き手（新しく立てた Claude の下請け 3 つ、10 枚ずつ）が書いた創作。人同士の会話ではない。
群: 間に入る発話（相づち / 割り込み）× 最後に名前が出る作業と最終返答の対象が 一致 / 不一致、各 6。加えて対応の決まらない 6（不明）。
状態の読み（Table）は run147 のまま、受け渡しの決め方は run148 のまま（i49zzzzz_task_reference）。ここでは学び直さず、決め方も替えない。

2 つの試験:
  対象を当てる（照会対象は渡さない）: 最終発話が、2 つの作業（候補 = カードの作業A・作業B の名前。入力として渡す）のどちらの話かを返す。
    直近名               履歴の全部（最後の発話も含む）で、一番後に名前が出た候補。配線の確かめ: 一致群で全部、不一致群で 0 に成るはず。
    直前の対象・新しい方 run148 の決め方を最終発話に当てた物。最終発話に候補の名前が有れば、その中で一番後の物。無ければ、最終発話より前の、
                         尋ねる側（1 番目の話し手）の一番近い発話で、一番後に名前が出た候補。最終発話が尋ねる側の物なら、引き継がない（手掛かり無し）。
    直前の対象・一つだけ 同じく、ただし尋ねる側の発話に候補が 1 つだけの時に限る。2 つなら特定不能。
    正解 = カードの最終返答の対象（不明は特定不能）。
  状態を読む（照会対象を渡す。従来の形）: run148 の 4 つ（今の方式・答えの中だけ・新しい方・一つだけ）と、
    対象を渡して最終発話を読む  正しい対象が最終発話の話だと外から渡し、最終発話の語の全部を Table で読む（言い換えの読みだけを測る）。
    正解 = カードの最終返答が伝える状態（不明は特定不能。照会対象は作業A）。根拠にした発話の番号も記す（最終発話か、それより前か）。
保留 = 手掛かり無し・同点・特定不能。不明では「保留できた」、解ける 24 では「誤って保留」として対にして記す。
発話の切り方（書き手ごとに形が違うため）: 「／」か「/」（前後の空白を含む）で切り、各片の頭の「印：」（全角か半角のコロン、印は 12 字まで）を話し手とする。
印の無い片は前の発話に繋ぐ。
乱数は使わない。手で置いた物: 発話の切り方、尋ねる側 = 1 番目の話し手、保留の扱い、run147・run148 から引き継いだ物。
"""
from __future__ import annotations

import re
from collections import Counter

import i49zzzz_target_verb as T
import i49zzzzz_task_reference as R

CUT = re.compile(r"\s*[／/]\s*")
WHO = re.compile(r"^([^：:「」]{1,12})[：:]\s*(.*)$", re.S)
TARGET_METHODS = ("直近名", "直前の対象・新しい方", "直前の対象・一つだけ")
STATE_METHODS = ("今の方式", "答えの中だけ", "直前の対象・新しい方", "直前の対象・一つだけ", "対象を渡して最終発話を読む")
NULL = "確かめの世界"
GROUPS = ("相づち・一致", "相づち・不一致", "割り込み・一致", "割り込み・不一致", "不明")


def utterances(history):
    """→ [(印, 中身)]。"""
    out = []
    for piece in CUT.split(history.strip()):
        if not piece:
            continue
        m = WHO.match(piece)
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
        elif out:
            out[-1] = (out[-1][0], out[-1][1] + "／" + piece)
        else:
            out.append(("", piece))
    return out


SEG = re.compile(r"[^。！？!?]*[。！？!?]+|[^。！？!?]+$")


def segments(text):
    """句点・疑問符・感嘆符で切った区間（終わりの記号を付けたまま）。"""
    return [g.strip() for g in SEG.findall(text) if g.strip()]


def last_name(text, cands):
    hits = {c: text.rfind(c) for c in cands if c in text}
    return max(hits, key=lambda c: (hits[c], len(c))) if hits else None


def pick_target(row, method):
    """→ (対象 / 保留の印, 名前を拾った発話の番号 か None)。"""
    us, cands = row["発話"], row["候補"]
    if method == "直近名":
        best = None
        for k, (_, text, *_r) in enumerate(us, 1):
            for c in cands:
                p = text.rfind(c)
                if p >= 0 and (best is None or (k, p) >= (best[1], best[2])):
                    best = (c, k, p)
        return (best[0], best[1]) if best else (T.NO_CLUE, None)
    n = len(us)
    fin = us[-1][1]
    name = last_name(fin, cands)
    if name:
        return name, n
    asker = us[0][0]
    if us[-1][0] == asker:
        return T.NO_CLUE, None
    for k in range(n - 1, 0, -1):
        if us[k - 1][0] == asker:
            h = R.hold_target(us[k - 1][1], cands, "新しい方" if method.endswith("新しい方") else "一つだけ")
            if h is None:
                return T.NO_CLUE, None
            return h, (None if h == R.UNDECIDABLE else k)
    return T.NO_CLUE, None


def measure(train, evals):
    """train = [dict(状態, 言い方の語)]（run147 の学び）。
    evals = [dict(ID, 群, 候補, 照会対象, 正解対象, 正解状態, 履歴の語, 発話=[(印, 中身, 語)])]。群・正解は採点にだけ使う。→ 数だけ。"""
    ex = [(T.feats(r["言い方の語"]), r["状態"]) for r in train]
    tab = T.Table(ex)
    null = T.Table([(f, y) for (f, _), y in zip(ex, T.golden_labels([y for _, y in ex]))])
    rows = []
    for r in evals:
        n = len(r["発話"])
        rr = dict(r, 対象たち=r["候補"])
        tgt = {m: pick_target(r, m) for m in TARGET_METHODS}
        whole = T.extract(r["履歴の語"], r["照会対象"])
        reads = {"今の方式": (tab.read(T.feats(whole["言い方"]))[0] if whole["述語に着いた"] else T.NO_CLUE, None)}
        for m, mode in (("答えの中だけ", None), ("直前の対象・新しい方", "新しい方"), ("直前の対象・一つだけ", "一つだけ")):
            a = R.answer_reads(rr, mode)
            reads[m] = (R.read_with(tab, a)[0], a["使った発話"])
        reads["対象を渡して最終発話を読む"] = (tab.read(T.feats(r["発話"][-1][2]))[0], n)
        a = R.answer_reads(rr, "新しい方")
        reads[NULL] = (R.read_with(null, a)[0], a["使った発話"])
        rows.append(dict(ID=r["ID"], 群=r["群"], 発話の数=n, 正解対象=r["正解対象"], 正解状態=r["正解状態"], 対象=tgt, 状態=reads,
                         一致した語=tab.read(T.feats(r["発話"][-1][2]))[1]))

    def where(k, n):
        return "無し" if k is None else ("最終発話" if k == n else f"{n - k} つ前")

    out = dict(学びの照会=len(train), 学びの語の種類=len(tab.c), 会話=len(rows), 発話の数=dict(sorted(Counter(x["発話の数"] for x in rows).items())),
               最終発話で学びの語と合った数=dict(sorted(Counter(x["一致した語"] for x in rows).items())), 対象を当てる={}, 状態を読む={})
    gs = [g for g in GROUPS if any(x["群"] == g for x in rows)]
    for m in TARGET_METHODS:
        e = {}
        for g in gs:
            xs = [x for x in rows if x["群"] == g]
            got = [x["対象"][m][0] for x in xs]
            e[g] = {"会話": len(xs), "当たり": sum(a == x["正解対象"] for a, x in zip(got, xs)), "保留": dict(Counter(a for a in got if a in R.HOLDS)),
                    "名前を拾った発話": dict(sorted(Counter(where(x["対象"][m][1], x["発話の数"]) for x in xs).items()))}
        solv = [x for x in rows if x["群"] != "不明"]
        unk = [x for x in rows if x["群"] == "不明"]
        e["対"] = {"不明で保留できた": f"{sum(x['対象'][m][0] in R.HOLDS for x in unk)} / {len(unk)}",
                   "解ける会話で誤って保留": f"{sum(x['対象'][m][0] in R.HOLDS for x in solv)} / {len(solv)}"}
        out["対象を当てる"][m] = e
    for m in STATE_METHODS + (NULL,):
        e = {}
        for g in gs:
            xs = [x for x in rows if x["群"] == g]
            got = [x["状態"][m][0] for x in xs]
            e[g] = {"会話": len(xs), "当たり": sum(a == x["正解状態"] for a, x in zip(got, xs)), "保留": dict(Counter(a for a in got if a in R.HOLDS)),
                    "根拠にした発話": dict(sorted(Counter(where(x["状態"][m][1], x["発話の数"]) for x in xs).items())),
                    "読みの行き先": dict(sorted(Counter(f"{x['正解状態']} → {a}" for a, x in zip(got, xs)).items()))}
        solv = [x for x in rows if x["群"] != "不明"]
        unk = [x for x in rows if x["群"] == "不明"]
        e["対"] = {"不明で保留できた": f"{sum(x['状態'][m][0] in R.HOLDS for x in unk)} / {len(unk)}",
                   "解ける会話で誤って保留": f"{sum(x['状態'][m][0] in R.HOLDS for x in solv)} / {len(solv)}",
                   "解ける会話の当たり": f"{sum(x['状態'][m][0] == x['正解状態'] for x in solv)} / {len(solv)}"}
        out["状態を読む"][m] = e
    out["行ごと"] = [dict(ID=x["ID"], 群=x["群"], 正解状態=x["正解状態"], 対象の当たり={m: x["対象"][m][0] == x["正解対象"] for m in TARGET_METHODS},
                        対象の保留={m: x["対象"][m][0] in R.HOLDS for m in TARGET_METHODS},
                        状態の読み={m: x["状態"][m][0] for m in STATE_METHODS + (NULL,)}) for x in sorted(rows, key=lambda x: x["ID"])]
    return out
