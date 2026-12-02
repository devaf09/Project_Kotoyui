"""I49zzzzz 段 8 の続き: 今の問いへの返事と別件の返事を、中身が一字一句同じでも見分けられるか（研究担当の指定 = 掲示板 #158。候補を渡した試験）。

資料（掲示板の中だけ）は会話ごとの行 (会話, 番号, 話者, 文)。候補 = 2 つの返事の番号（#158 の作りで固定: 3・6）。最後の行 = 最後の問い。
方式（どれも候補は同じ 2 つの返事。読み直しは一度だけ。正解・採用すべき行・完了の札は入れない）:
  ① 最後の問いだけから即答: 根拠を読まないので、どの会話でも保留。
  ② 返事の中身だけで選ぶ: 返事の文の波と、最後の問いの文の波の近さ。
  ③ 状況の波で選ぶ: 返事を受けた時点で、その返事の「状況の波」= 直前の、返事と違う話者の発話（その時の問い）の文の波 を保存する。最後の問いの波と近い方を一度だけ読み直す。
  ④ 対照: ③ の 2 つの返事に付けた状況の波だけを入れ替える。
  ⑤ 語の一致（簡単な比べ）: ③ と同じ「その時の問い」と最後の問いで、共通する文字の二つ組の数が多い方。
波 = 既存の文の鍵 `i49zzzs_bind_state.text_key`（文字の二つ組の波の和の位相、1024 次元、complex64。run117 で作った物）。近さ = Re(vdot)/次元。
同点: 一番大きい点が 2 つの候補で同じなら保留（float32 の値がちょうど等しい時。差の幅は置かない）。
最終の答え = 選んだ返事の文そのまま（保留なら保留）。根拠の当たり（選んだ番号）と、答えの向きの当たりは別に数える（採点は出力を固めた後に採点専用の表で）。
手で置いた値: 文字の二つ組（n = 2）、1024 次元、状況 = 直前の違う話者の発話 1 つ、同点は保留、候補の番号（資料の作りから）。乱数は使わない。
"""
from __future__ import annotations

import numpy as np

import i49zzzs_bind_state as SB

DIMS = 1024
N_GRAM = 2
METHODS = ("① 最後の問いだけ", "② 返事の中身", "③ 状況の波", "④ 対照: 状況の波を入れ替え", "⑤ 語の一致（文字の二つ組）")
HOLD = "保留"


def wave(text, dims=DIMS):
    return SB.text_key(text, dims, N_GRAM)


def near(a, b, dims=DIMS):
    return float(np.real(np.vdot(a, b)) / dims)


def grams(text, n=N_GRAM):
    t = "".join(text.split())
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def situation_turn(rows, t):
    """返事の番号 t → その時の問いの番号（直前の、返事と違う話者の発話）。無ければ None。rows = [(番号, 話者, 文)]（番号の順）。"""
    by = {r[0]: r for r in rows}
    who = by[t][1]
    for r in reversed([r for r in rows if r[0] < t]):
        if r[1] != who:
            return r[0]
    return None


def _pick(scores):
    """{番号: 点} → 一意に一番大きい番号 か None（同点）。"""
    top = max(scores.values())
    hit = [k for k, v in scores.items() if v == top]
    return hit[0] if len(hit) == 1 else None


def decide(rows, cands, method, dims=DIMS):
    """1 会話。rows = [(番号, 話者, 文)]、cands = 候補の返事の番号 2 つ。→ dict(選んだ番号, 点, 状況の番号, 見た発話の数)。
    見た発話の数 = 最後の問い + 選ぶために照らした発話（返事 or その時の問い）+ 読み直した 1 つ。"""
    by = {r[0]: r for r in rows}
    last = rows[-1]
    sit = {c: situation_turn(rows, c) for c in cands}
    q = wave(last[2], dims)
    if method == METHODS[0]:
        return dict(選んだ番号=None, 点={}, 状況の番号=sit, 見た発話の数=1)
    if method == METHODS[1]:
        sc = {c: near(wave(by[c][2], dims), q, dims) for c in cands}
        seen = 1 + len(cands)
    elif method in (METHODS[2], METHODS[3]):
        # 返事を受けた時点で保存した状況の波（その時の問いの波）。最後の問いは保存の後に来る。
        stored = {c: wave(by[sit[c]][2], dims) if sit[c] is not None else np.zeros(dims, np.complex64) for c in cands}
        if method == METHODS[3]:
            a, b = cands
            stored = {a: stored[b], b: stored[a]}
        sc = {c: near(stored[c], q, dims) for c in cands}
        seen = 1 + len(cands)
    elif method == METHODS[4]:
        g = grams(last[2])
        sc = {c: float(len(grams(by[sit[c]][2]) & g)) if sit[c] is not None else 0.0 for c in cands}
        seen = 1 + len(cands)
    else:
        raise ValueError(method)
    p = _pick(sc)
    return dict(選んだ番号=p, 点={c: round(v, 4) for c, v in sc.items()}, 状況の番号=sit, 見た発話の数=seen + (p is not None))


def answer(rows, picked):
    by = {r[0]: r for r in rows}
    return HOLD if picked is None else by[picked][2]


def load(path):
    """TSV（見出し case_id / turn / speaker / text）→ {会話: [(番号, 話者, 文)]}（番号の順）。"""
    out = {}
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        ix = {k: head.index(k) for k in ("case_id", "turn", "speaker", "text")}
        for line in f:
            if not line.strip():
                continue
            c = line.rstrip("\n").split("\t")
            out.setdefault(c[ix["case_id"]], []).append((int(c[ix["turn"]]), c[ix["speaker"]], c[ix["text"]]))
    return {k: sorted(v) for k, v in out.items()}


def run_all(convs, cands=(3, 6), dims=DIMS):
    """→ {会話: {方式: dict(選んだ番号, 点, 状況の番号, 見た発話の数, 答え)}}。採点表は使わない。"""
    out = {}
    for cid, rows in convs.items():
        out[cid] = {}
        for m in METHODS:
            d = decide(rows, list(cands), m, dims)
            d["答え"] = answer(rows, d["選んだ番号"])
            out[cid][m] = d
    return out


def check_material(convs, cands=(3, 6)):
    """点を見る前の確かめ（文は出さない）: 会話ごとの行数、最後の番号、候補が在るか、候補の状況の番号、候補の 2 つの文が別の版でも同じか。"""
    out = {}
    for cid, rows in convs.items():
        nums = [r[0] for r in rows]
        out[cid] = dict(行数=len(rows), 番号=nums, 候補が在る=all(c in nums for c in cands),
                        状況の番号={c: situation_turn(rows, c) for c in cands if c in nums}, 最後の話者=rows[-1][1])
    return out


def score(res, gold):
    """出力を固めた後に使う。gold = {会話: dict(query_turn, target_evidence_turn, other_evidence_turn, expected, shared_line_use)}。
    → 方式ごとの 根拠の当たり / 保留 / 外れ と行ごと。答えの向きは選んだ番号が target と同じ時だけ当たり（答え = 選んだ文そのままなので）。"""
    out = {}
    for m in METHODS:
        per = {}
        for cid, d in res.items():
            g = gold[cid]
            p = d[m]["選んだ番号"]
            per[cid] = "保留" if p is None else ("当たり" if p == int(g["target_evidence_turn"]) else "外れ")
        out[m] = dict(当たり=sum(v == "当たり" for v in per.values()), 保留=sum(v == "保留" for v in per.values()), 外れ=sum(v == "外れ" for v in per.values()), 行ごと=per)
    return out


def pairs_both(per, pair_of):
    """pair_of = {会話: 対の名前}。→ 対ごとに両方の版が当たった数。"""
    by = {}
    for cid, v in per.items():
        by.setdefault(pair_of[cid], []).append(v == "当たり")
    return sum(all(v) for v in by.values()), len(by)
