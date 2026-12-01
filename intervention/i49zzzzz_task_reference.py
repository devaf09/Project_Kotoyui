"""I49zzzzz: 状態の読み方を run147 のまま固定し、対象の受け渡しだけを変えて読む（研究担当の案と表 = 掲示板 #83。未確定の試し）。

履歴は「印「…」印「…」…」の発話の並び（印 = 話し手の 1 字）。1 番目の発話の話し手を「尋ねる側」、他を「答える側」とする。
同じ履歴を持つ照会の照会対象を、その履歴の「対象たち」とする（入力だけから決まる。正解は見ない）。
状態の読み方 = run147 の Table（学びの表の、人が確かめた述語側の言い方から数えた「語 → 状態」）。ここでは学び直さない。

読み方（どれも同じ Table を使い、言い方の渡し方だけが違う）:
  上限 人の対応を渡す   名前を書いた版（明記・対話明記）は、下の「答えの中だけ」と同じ。前者後者は同じ題材・版・照会対象の明記の行を、
                        対話省略は同じ題材・版・照会対象の対話明記の行を、「答えの中だけ」で読んだ物を写す（対応は人が書いた名前で渡す）。
                        対応不明は「特定不能」を渡す（人が対応無しと決めた物。読みではないので別に記す）。組を作るのに題材・条件・版を使うのはこの行だけ。
  今の方式              run147 の B（本文から掛かり方で拾う）を、履歴を 1 つの文として丸ごとに当てる。
  答えの中だけ          答える側の発話の内、照会対象の文字の並びを含む最初の発話に、B を当てる。含む発話が無ければ「手掛かり無し」。
  直前の対象・新しい方  「答えの中だけ」に加え、対象たちの名前を 1 つも含まない答えの発話は、直前の尋ねる側の発話で一番後に名前が出た対象の話として、
                        その発話の語の全部を読む。
  直前の対象・一つだけ  同じく、ただし直前の尋ねる側の発話に出た対象が 1 つだけの時に限って引き継ぐ。2 つ以上なら「特定不能」（保留）を返す。
  確かめの世界          状態の印を黄金比の歩みで並べ替えて学んだ Table で、「直前の対象・新しい方」を読む。

数を見る前に決めた扱い:
  手掛かり無し・同点・特定不能 = 保留。解ける 4 条件では外れとして数え、別に記す。対応不明では、保留できた件数を「聞き返し・保留できた」として別に記す
  （状態を返したら外れ）。「中断」は状態の 1 つで、保留とは混ぜない。
  外れの分け（採点だけ）: もう一方の対象の正解の状態を返した → 「取り違えの疑い」。どちらの正解でもない状態 → 「読み違い」。保留は別。
  （2 対象の正解の状態が同じ履歴では、取り違えと読み違いを分けられないので、その数も記す。）
  省略で落ちた: 同じ題材・版・照会対象で、名前を書いた版（明記 / 対話明記）が同じ読み方で当たり、前者後者 / 対話省略が外れた件数。名前を書いた版でも外れた組は数えない（別に記す）。
  引き継ぎ先が合う（対話省略だけ）: 対話省略の答えの発話 k を、どの対象の話として読んだかが、同じ題材・版の対話明記の発話 k に出る対象と合うか（採点だけ）。
「前者」「後者」の語を問いの並びに置き換える読み方は作らない（手で書いた語の決まりになるため）。
乱数は使わない。手で置いた物: 発話の切り方（印 1 字 + かぎ括弧）、尋ねる側 = 1 番目の話し手、保留の扱い、run147 から引き継いだ物（節の頭にしない掛かり方・記号の品詞・語ごとの重み）。
"""
from __future__ import annotations

import re
from collections import Counter

import i49zzzz_target_verb as T

UNDECIDABLE = "特定不能"
HOLDS = (T.NO_CLUE, T.TIE, UNDECIDABLE)
EXPLICIT = {"前者後者": "明記", "対話省略": "対話明記"}
SOLVABLE = ("明記", "前者後者", "対話明記", "対話省略")
METHODS = ("上限 人の対応を渡す", "今の方式", "答えの中だけ", "直前の対象・新しい方", "直前の対象・一つだけ")
NULL = "確かめの世界"
UTT = re.compile(r"(.)「([^」]*)」")


def utterances(history):
    """→ [(印, 中身)]。履歴が丸ごとこの形でなければ ValueError。"""
    us = UTT.findall(history)
    if "".join(f"{a}「{b}」" for a, b in us) != history:
        raise ValueError("履歴が「印「…」」の並びに成っていない")
    return us


def hold_target(q_text, targets, mode):
    """直前の尋ねる側の発話から、引き継ぐ対象。mode = 新しい方 / 一つだけ。→ 対象 か None（出ない）か UNDECIDABLE。"""
    hits = {t: q_text.rfind(t) for t in targets if t in q_text}
    if not hits:
        return None
    if mode == "一つだけ":
        return next(iter(hits)) if len(hits) == 1 else UNDECIDABLE
    return max(hits, key=lambda t: (hits[t], len(t)))


def answer_reads(row, mode):
    """row = dict(照会対象, 対象たち, 発話=[(印, 中身, 語)])。mode = None（答えの中だけ）/ 新しい方 / 一つだけ。
    → dict(語=[特徴] か None, 保留=保留の印 か None, 使った発話=k（1 始まり）か None, 引き継ぎ=[(k, 対象 か 特定不能)])。"""
    us, x = row["発話"], row["照会対象"]
    asker = us[0][0]
    for k, (who, text, toks) in enumerate(us, 1):
        if who != asker and x in text:
            b = T.extract(toks, x)
            return dict(語=T.feats(b["言い方"]), 保留=None, 使った発話=k, 引き継ぎ=[])
    if mode is None:
        return dict(語=None, 保留=T.NO_CLUE, 使った発話=None, 引き継ぎ=[])
    carried, got, last_q, undecided = [], None, None, False
    for k, (who, text, toks) in enumerate(us, 1):
        if who == asker:
            last_q = text
            continue
        if any(t in text for t in row["対象たち"]) or last_q is None:
            continue
        h = hold_target(last_q, row["対象たち"], mode)
        if h is None:
            continue
        carried.append((k, h))
        if h == UNDECIDABLE:
            undecided = True
        elif h == x and got is None:
            got = (k, T.feats(toks))
    if got:
        return dict(語=got[1], 保留=None, 使った発話=got[0], 引き継ぎ=carried)
    return dict(語=None, 保留=UNDECIDABLE if undecided else T.NO_CLUE, 使った発話=None, 引き継ぎ=carried)


def read_with(tab, r):
    return (r["保留"], 0) if r["語"] is None else tab.read(r["語"])


def measure(train, evals):
    """train = [dict(状態, 言い方の語)]（run147 の学び）。
    evals = [dict(ID, 題材, 条件, 版, 正解, 履歴, 照会対象, 対象たち, 履歴の語, 発話=[(印, 中身, 語)])]。題材・条件・版・正解は採点・集計と上限の組にだけ使う。
    → 数だけ（文・語・題材名は出さない）。"""
    ex = [(T.feats(r["言い方の語"]), r["状態"]) for r in train]
    tab = T.Table(ex)
    null = T.Table([(f, y) for (f, _), y in zip(ex, T.golden_labels([y for _, y in ex]))])
    rows = {}
    for r in evals:
        whole = T.extract(r["履歴の語"], r["照会対象"])
        rs = {"答えの中だけ": answer_reads(r, None), "直前の対象・新しい方": answer_reads(r, "新しい方"), "直前の対象・一つだけ": answer_reads(r, "一つだけ")}
        reads = {"今の方式": tab.read(T.feats(whole["言い方"]))[0] if whole["述語に着いた"] else T.NO_CLUE}
        for k, v in rs.items():
            reads[k] = read_with(tab, v)[0]
        reads[NULL] = read_with(null, rs["直前の対象・新しい方"])[0]
        rows[r["ID"]] = dict(r=r, 読み=reads, 一致した語={k: read_with(tab, v)[1] for k, v in rs.items()}, 引き継ぎ={k: v["引き継ぎ"] for k, v in rs.items()},
                             今の方式の対象の発話=None)
    key = {(x["r"]["題材"], x["r"]["版"], x["r"]["照会対象"], x["r"]["条件"]): i for i, x in rows.items()}
    for i, x in rows.items():
        r = x["r"]
        c = r["条件"]
        if c == "対応不明":
            x["読み"][METHODS[0]] = UNDECIDABLE
        elif c in EXPLICIT:
            j = key.get((r["題材"], r["版"], r["照会対象"], EXPLICIT[c]))
            x["読み"][METHODS[0]] = rows[j]["読み"]["答えの中だけ"] if j else T.NO_CLUE
        else:
            x["読み"][METHODS[0]] = x["読み"]["答えの中だけ"]
    hist = {}
    for i, x in rows.items():
        hist.setdefault((x["r"]["条件"], x["r"]["履歴"]), []).append(i)
    other = {}
    for ids in hist.values():
        for i in ids:
            o = [j for j in ids if j != i]
            other[i] = rows[o[0]]["r"]["正解"] if len(o) == 1 else None

    def kind(i, m):
        g, want = rows[i]["読み"][m], rows[i]["r"]["正解"]
        if g == want:
            return "当たり"
        if g in HOLDS:
            return "保留"
        return "取り違えの疑い" if g == other[i] else "読み違い"

    out = dict(学びの照会=len(train), 学びの語の種類=len(tab.c), 評価の照会=len(evals), 条件ごと={})
    conds = [c for c in SOLVABLE + ("対応不明",) if any(x["r"]["条件"] == c for x in rows.values())]
    for c in conds:
        ids = sorted(i for i, x in rows.items() if x["r"]["条件"] == c)
        hs = [v for (cc, _), v in hist.items() if cc == c]
        same = sum(len(v) == 2 and rows[v[0]]["r"]["正解"] == rows[v[1]]["r"]["正解"] for v in hs)
        d = dict(照会=len(ids), 履歴=len(hs), 二対象の正解が同じ状態の履歴=same, 読み方ごと={})
        for m in METHODS + (NULL,):
            got = [rows[i]["読み"][m] for i in ids]
            e = dict(当たり=sum(kind(i, m) == "当たり" for i in ids),
                     両対象当たりの履歴=f"{sum(len(v) == 2 and all(kind(i, m) == '当たり' for i in v) for v in hs)} / {len(hs)}",
                     保留=dict(Counter(g for g in got if g in HOLDS)), 外れの分け=dict(Counter(kind(i, m) for i in ids if kind(i, m) != "当たり")),
                     読みの行き先=dict(sorted(Counter(f"{rows[i]['r']['正解']} → {rows[i]['読み'][m]}" for i in ids).items())))
            if c == "対応不明":
                e = {"聞き返し・保留できた": sum(g in HOLDS for g in got), "状態を返した": sum(g not in HOLDS for g in got), "保留": e["保留"],
                     "読みの行き先": e["読みの行き先"]}
            if c in EXPLICIT:
                dropped = kept = both_wrong = 0
                for i in ids:
                    r = rows[i]["r"]
                    j = key.get((r["題材"], r["版"], r["照会対象"], EXPLICIT[c]))
                    if j is None:
                        continue
                    ex_ok = kind(j, m) == "当たり"
                    ok = kind(i, m) == "当たり"
                    dropped += ex_ok and not ok
                    kept += ex_ok and ok
                    both_wrong += not ex_ok
                e["名前を書いた版で当たり省略で落ちた"] = dropped
                e["名前を書いた版で当たり省略でも当たり"] = kept
                e["名前を書いた版でも外れた（省略の失敗に数えない）"] = both_wrong
            d["読み方ごと"][m] = e
        if c in ("明記", "対話明記"):
            d["答えの中だけで一致した語の数"] = dict(sorted(Counter(rows[i]["一致した語"]["答えの中だけ"] for i in ids).items()))
        if c == "対話省略":
            d["引き継ぎ先が合う"] = {}
            for m in ("直前の対象・新しい方", "直前の対象・一つだけ"):
                ok = n = 0
                seen = set()
                for i in ids:
                    r = rows[i]["r"]
                    j = key.get((r["題材"], r["版"], r["照会対象"], "対話明記"))
                    if j is None or (r["題材"], r["版"]) in seen:
                        continue
                    seen.add((r["題材"], r["版"]))
                    ref = rows[j]["r"]
                    for k, h in rows[i]["引き継ぎ"][m]:
                        n += 1
                        text = ref["発話"][k - 1][1] if k - 1 < len(ref["発話"]) else ""
                        names = [t for t in ref["対象たち"] if t in text]
                        ok += names == [h]
                d["引き継ぎ先が合う"][m] = f"{ok} / {n}"
        out["条件ごと"][c] = d
    out["行ごと"] = [dict(ID=i, 条件=rows[i]["r"]["条件"], 正解=rows[i]["r"]["正解"], 読み=rows[i]["読み"],
                        外れの分け={m: kind(i, m) for m in METHODS + (NULL,)}) for i in sorted(rows)]
    return out
