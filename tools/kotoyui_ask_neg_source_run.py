"""506 節の、否定の付く先を出所付きで残す状態と印を、未見の文の組で 1 度だけ確かめる（研究担当 #1281、測る側の claude、1 回）。

  python tools/kotoyui_ask_neg_source_run.py --out 出力.json

既存の部品だけを使う（i49zzzz_target_verb の target_tokens・span_root・is_head・clause_head・extract・segment、
  i49_ledger_entry の NEG）。状態と印は 506 節の決め方のまま。自動で止める事・表の更新は無し。
材料（先に固定、18 文、504 節の 12 文は使わない）: 名は 鍋・瓶 と 鞄・傘。
  前半否定・後半否定 × 読点なし・あり × 左右（8）、同じ述語の共有（否定）× 読点なし・あり × 左右（4）、
  共有の肯定の対照（2）、主題の直後の読点（2）、両方否定（2）。
手の正解（手置き）: 対象ごとに、正しい述語の始まりの字と、その字が文の中で何度目か、否定の有無（ANSWER）。
読み 1: extract と同じ辿り方の頭（述語）と、言い方の中の ぬ・ない の番号。読み 2: segment の区間と、その中の ぬ・ない の番号。
状態: 読み 2 が文全体（区切りの記号が無い）なら比べない（読み 1 が在れば「裏付けなし」、空なら「読み 1 は空・読み 2 は文全体」）。
  切れた区間なら: 両方在り同じ組 = 一致、違う組 = 食い違い、片方が空 = 片方だけ。
印（手で決めた観測項目、504 節の結果を見た後に決めた物）: 二重の係り = 1 つの語に 2 つの名が nsubj で掛かる。
  挟まり = 対象と読み 1 の述語の間に、別の頭の語と別の名が在る。
読みの別: 述語に届かない（頭なし）／正しい（述語の位置と否定が手と同じ）／逆（述語の位置は同じで否定が違う）／
  述語が違う（否定は同じ）／述語も否定も違う。返す物: 状態・印ごとに、正しい読みと誤りの読みに立った数と重なり。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49zzzz_target_verb as TV  # noqa: E402

VERSION = "否定の出所の確かめ v0"
# 名: 文 , {対象: (述語の始まりの字, 何度目か（0 から）, 否定)}
CASES = {
    "前半否定・鍋": ("鍋は洗っていないけど瓶は洗った", {"鍋": ("洗", 0, True), "瓶": ("洗", 1, False)}),
    "前半否定・瓶": ("瓶は洗っていないけど鍋は洗った", {"瓶": ("洗", 0, True), "鍋": ("洗", 1, False)}),
    "前半否定・鍋・読点": ("鍋は洗っていないけど、瓶は洗った", {"鍋": ("洗", 0, True), "瓶": ("洗", 1, False)}),
    "前半否定・瓶・読点": ("瓶は洗っていないけど、鍋は洗った", {"瓶": ("洗", 0, True), "鍋": ("洗", 1, False)}),
    "後半否定・鍋": ("鍋は洗ったけど瓶は洗っていない", {"鍋": ("洗", 0, False), "瓶": ("洗", 1, True)}),
    "後半否定・瓶": ("瓶は洗ったけど鍋は洗っていない", {"瓶": ("洗", 0, False), "鍋": ("洗", 1, True)}),
    "後半否定・鍋・読点": ("鍋は洗ったけど、瓶は洗っていない", {"鍋": ("洗", 0, False), "瓶": ("洗", 1, True)}),
    "後半否定・瓶・読点": ("瓶は洗ったけど、鍋は洗っていない", {"瓶": ("洗", 0, False), "鍋": ("洗", 1, True)}),
    "共有否定・鞄": ("鞄も傘も届いていない", {"鞄": ("届", 0, True), "傘": ("届", 0, True)}),
    "共有否定・傘": ("傘も鞄も届いていない", {"傘": ("届", 0, True), "鞄": ("届", 0, True)}),
    "共有否定・鞄・読点": ("鞄も、傘も届いていない", {"鞄": ("届", 0, True), "傘": ("届", 0, True)}),
    "共有否定・傘・読点": ("傘も、鞄も届いていない", {"傘": ("届", 0, True), "鞄": ("届", 0, True)}),
    "共有肯定・鞄": ("鞄も傘も届いた", {"鞄": ("届", 0, False), "傘": ("届", 0, False)}),
    "共有肯定・傘": ("傘も鞄も届いた", {"傘": ("届", 0, False), "鞄": ("届", 0, False)}),
    "主題の読点・鍋": ("鍋は、洗っていないけど瓶は洗った", {"鍋": ("洗", 0, True), "瓶": ("洗", 1, False)}),
    "主題の読点・瓶": ("瓶は、洗っていないけど鍋は洗った", {"瓶": ("洗", 0, True), "鍋": ("洗", 1, False)}),
    "両方否定・鍋": ("鍋は洗っていないし瓶も洗っていない", {"鍋": ("洗", 0, True), "瓶": ("洗", 1, True)}),
    "両方否定・瓶": ("瓶は洗っていないし鍋も洗っていない", {"瓶": ("洗", 0, True), "鍋": ("洗", 1, True)}),
}
STATES = ("一致", "食い違い", "片方だけ", "裏付けなし", "読み 1 は空・読み 2 は文全体", "両方空")
KINDS = ("正しい", "逆", "述語が違う", "述語も否定も違う", "述語に届かない")
MARKS = ("食い違い", "二重の係り", "挟まり")


def nth(text, ch, k):
    i = -1
    for _ in range(k + 1):
        i = text.index(ch, i + 1)
    return i


def starts(toks):
    out, k = {}, 0
    for t in toks:
        out[t[0]] = k
        k += len(t[5])
    return out


def head_of(toks, target):
    """extract と同じ辿り方の頭。→ (対象の語, 頭 か None)。"""
    tt = TV.target_tokens(toks, target)
    if not tt:
        return tt, None
    root = TV.span_root(toks, tt)
    by = {x[0]: x for x in toks}
    head = TV.clause_head(toks, root) if not TV.is_head(root) else TV.clause_head(toks, by.get(root[3], root))
    return tt, head


def negs(ts):
    return sorted(t[0] for t in ts if t[1] in LE.NEG)


def state_of(r1, r2, whole):
    if whole:
        return STATES[3] if r1 is not None else STATES[4]
    if r1 is None and r2 is None:
        return STATES[5]
    if r1 is None or r2 is None:
        return STATES[2]
    return STATES[0] if r1 == r2 else STATES[1]


def run(parse):
    res = dict(版=VERSION, 例={}, 数={})
    rows = []
    for name, (text, ans) in CASES.items():
        toks = [tuple(t) for t in parse(text)]
        st = starts(toks)
        whole = not any(t[5] in TV.CUTS for t in toks)
        names_t = {n: TV.target_tokens(toks, n) for n in ans}
        name_ids = {n: {t[0] for t in v} for n, v in names_t.items()}
        nsubj = {}
        for n, ids in name_ids.items():
            for t in toks:
                if t[0] in ids and t[4] == "nsubj":
                    nsubj.setdefault(t[3], set()).add(n)
        double = any(len(v) >= 2 for v in nsubj.values())
        per = {}
        for n, (ch, k, neg) in ans.items():
            tt, head = head_of(toks, n)
            ex = TV.extract(toks, n)
            r1 = negs(ex["言い方"]) if head is not None else None
            seg = TV.segment(toks, n)
            r2 = negs(seg) if seg else None
            state = state_of(r1, r2, whole)
            want = nth(text, ch, k)
            if head is None:
                kind = KINDS[4]
            else:
                same_p, same_n = st[head[0]] == want, bool(r1) == neg
                kind = KINDS[0] if same_p and same_n else KINDS[1] if same_p else KINDS[2] if same_n else KINDS[3]
            other = [m for m in ans if m != n]
            between = False
            if head is not None and tt:
                lo, hi = sorted((tt[0][0], head[0]))
                mid = [t for t in toks if lo < t[0] < hi]
                between = any(TV.is_head(t) for t in mid) and any(t[0] in name_ids[m] for t in mid for m in other)
            marks = {MARKS[0]: state == STATES[1], MARKS[1]: double, MARKS[2]: between}
            per[n] = dict(手=dict(述語の位置=want, 否定=neg), 読み1=dict(述語=(head[5] if head else None),
                          述語の位置=(st[head[0]] if head else None), 否定の番号=r1),
                          読み2=dict(区間=[t[5] for t in seg], 否定の番号=r2, 文全体=whole), 状態=state, 読み=kind, 印=marks)
            rows.append((kind, state, marks))
        res["例"][name] = dict(文=text, 語=[[t[0], t[1], t[2], t[3], t[4], t[5]] for t in toks], 対象=per)
    res["数"]["読み"] = {k: sum(r[0] == k for r in rows) for k in KINDS}
    res["数"]["状態"] = {s: {k: sum(r[1] == s and r[0] == k for r in rows) for k in KINDS} for s in STATES}
    res["数"]["印"] = {m: dict(正しい側=sum(r[2][m] and r[0] == KINDS[0] for r in rows),
                               誤りの側=sum(r[2][m] and r[0] != KINDS[0] for r in rows)) for m in MARKS}
    res["数"]["誤りのうち印が 1 つも立たない"] = sum(r[0] != KINDS[0] and not any(r[2].values()) for r in rows)
    res["数"]["重なり"] = {"%s と %s" % (a, b): sum(r[2][a] and r[2][b] for r in rows)
                         for i, a in enumerate(MARKS) for b in MARKS[i + 1:]}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as P
    res = run(P.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for name, v in res["例"].items():
        w(dict(例=name, 語=[(t[1], t[2], t[3], t[4]) for t in v["語"]]))
        for n, y in v["対象"].items():
            w(dict(例=name, 対象=n, **y))
    w(res["数"])


if __name__ == "__main__":
    main()
