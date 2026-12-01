"""I49zzzz: 対象に掛かる述語と、その後ろの言い方から、状態を学ぶ（研究担当と持ち主の案 (b) = 掲示板 #81。未確定の試し）。

run144〜run146 で、「学びの例との近さで、一番近い例の状態を写す」形は、文字の重なりを越えなかった。ここでは読み方を替え、
「述語側の言い方の語 → 状態」の結び付きを、学びの例から数えて持つ。読む時は、言い方に出た語ごとに、その語の状態の割合を足して、一番大きい状態を返す。
同じ読み方を固定したまま、評価の側の「述語側の言い方」の渡し方だけを替えて比べる:
  A  人が確かめた「述語と後続表現」を渡す（上限寄り）
  B  文と照会対象だけから、述語側を自分で拾う（掛かり方を辿る）
  比べ役 1  文全体（対象を見ない）
  比べ役 2  対象の文字列を含む区切り（読点・句点で切った区間）から、対象の語を除いた物
学びは、どの条件でも同じ（学び用の表の、人が確かめた述語側の言い方から数える）。状態の語の表は手で作らない。

語 = [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)]（記号も残す。区切りに使う）。語の切り方は A・B・比べ役で共通（GiNZA の見出し語）。
特徴 = 記号を除く語の見出し語（品詞で落とさない。「途中で」「今も」「最後まで」なども入る）。

数を見る前に決めた扱い（研究担当の指定 = #81）:
  手掛かり無し  評価の言い方の語が、学びの語と 1 つも一致しない → 「手掛かり無し」と返す（外れとして数え、別に記す）
  同点          一番大きい状態が 2 つ以上 → 「同点」と返す（外れとして数え、別に記す）
  語ごとの重み  語ごとに、学びでの状態の割合（その語の数で割る）。どの語も 1 票。
B の拾い方:
  1. 文の表の形を並べた中で、照会対象の文字列が最初に出る所に重なる語を、照会対象の語とする（見つからない時は、表の形か見出し語が照会対象と重なる名詞）。
  2. 照会対象の語の内、掛かる先が外に有る語から、掛かる先を辿って、最初に着く節の頭の述語（動詞・形容詞。掛かり方が aux・fixed・compound・flat の物は節の頭にしない）。
  3. その節 = 「辿って最初に着く節の頭」がその述語に成る語の全部。そこから対象の語と、対象に掛かる語を除いた物が、述語側の言い方。
  対象が見つからない・述語に着かない → 「手掛かり無し」。
採点（B）: 述語が合うか（拾った節の頭の述語の表の形が、人の述語側の言い方の中に有るか）、手掛かりを落としていないか（人の言い方の見出し語が、拾った言い方に全部有るか）、最後の状態が合うか、を分けて数える。
群: 題材を、その題材の照会の ID の一番小さい物の順に並べ、前半と後半に分ける（研究担当の E01〜03 / E04〜06）。
直した事（学びの表で自分を読む確かめの後。評価の表では数えていない）: 照会対象の語の探し方を、名詞の一致から、文字の並びの位置に替えた（学びの 24 照会の内 1 つで、対象の語が名詞として見つからなかったため）。群の分け方を、題材の名前の順から、ID の順に替えた。
乱数は使わない。手で置いた物: 節の頭にしない掛かり方、記号の品詞、区切りに使う記号（、。）、語ごとの重み（割合・等しい票）。
"""
from __future__ import annotations

from collections import Counter

import i49zzzv_word_gate as G

PRED = ("VERB", "ADJ")
NOUNS = ("NOUN", "PROPN")
SKIP = ("PUNCT", "SYM", "SPACE")
NOT_HEAD = ("aux", "fixed", "compound", "flat")
CUTS = ("、", "。", "，", "．", ",", ".")
NO_CLUE, TIE = "手掛かり無し", "同点"
CONDS = ("A 人の述語側を渡す", "B 本文から拾う", "比べ役 1 文全体", "比べ役 2 対象を含む区切り")


def read_conllu(path):
    """conllu → {sent_id: [(番号, 見出し語, UPOS, 掛かる先, 掛かり方, 表の形)]}（記号も残す）。"""
    out, sid, toks = {}, None, []
    with open(path, encoding="utf-8") as f:
        for raw in list(f) + [""]:
            ln = raw.rstrip("\n")
            if ln.startswith("# sent_id = "):
                sid, toks = ln[len("# sent_id = "):].strip(), []
            elif ln and not ln.startswith("#"):
                c = ln.split("\t")
                if len(c) >= 8 and c[0].isdigit():
                    toks.append((int(c[0]), c[2], c[3], int(c[6]) if c[6].isdigit() else 0, c[7], c[1]))
            elif not ln and sid is not None:
                out[sid] = toks
                sid = None
    return out


def feats(toks):
    return [t[1] for t in toks if t[2] not in SKIP]


def is_head(t):
    return t[2] in PRED and t[4] not in NOT_HEAD


def clause_head(toks, t):
    """t から掛かる先を辿って、最初に着く節の頭（自分を含む）。無ければ None。"""
    by, seen, cur = {x[0]: x for x in toks}, set(), t
    while cur is not None and cur[0] not in seen:
        seen.add(cur[0])
        if is_head(cur):
            return cur
        cur = by.get(cur[3])
    return None


def target_tokens(toks, target):
    """照会対象の語。文の表の形を並べた中で、照会対象の文字列が最初に出る所に重なる語（記号は除く）。
    見つからない時は、表の形か見出し語が照会対象と重なる名詞（前の形）。"""
    if not target:
        return []
    surf, spans, k = "", [], 0
    for t in toks:
        spans.append((k, k + len(t[5])))
        surf += t[5]
        k += len(t[5])
    at = surf.find(target)
    if at >= 0:
        hit = [t for t, (a, b) in zip(toks, spans) if a < at + len(target) and b > at and t[2] not in SKIP]
        if hit:
            return hit
    return [t for t in toks if t[2] in NOUNS and (t[5] in target or t[1] in target or target in t[5] or target in t[1])]


def span_root(toks, tt):
    """照会対象の語の内、掛かる先がその外に有る物（無ければ最後の語）。"""
    ids = {t[0] for t in tt}
    out = [t for t in tt if t[3] not in ids]
    return out[0] if out else tt[-1]


def subtree(toks, root):
    """root と、root に（辿って）掛かる語の番号。"""
    kids = {}
    for t in toks:
        kids.setdefault(t[3], []).append(t[0])
    out, stack = set(), [root[0]]
    while stack:
        k = stack.pop()
        if k not in out:
            out.add(k)
            stack.extend(kids.get(k, []))
    return out


def extract(toks, target):
    """B の拾い方。→ dict(言い方=[語], 述語=表の形 か None, 対象が見つかった, 述語に着いた)。"""
    tt = target_tokens(toks, target)
    if not tt:
        return dict(言い方=[], 述語=None, 対象が見つかった=False, 述語に着いた=False, 節の順=None)
    root = span_root(toks, tt)
    head = clause_head(toks, root) if not is_head(root) else clause_head(toks, {x[0]: x for x in toks}.get(root[3], root))
    if head is None:
        return dict(言い方=[], 述語=None, 対象が見つかった=True, 述語に着いた=False, 節の順=None)
    drop = set().union(*(subtree(toks, t) for t in tt))
    expr = [t for t in toks if t[0] not in drop and clause_head(toks, t) is head]
    order = [t[0] for t in toks if is_head(t)].index(head[0]) + 1
    return dict(言い方=expr, 述語=head[5], 対象が見つかった=True, 述語に着いた=True, 節の順=order)


def segment(toks, target):
    """比べ役 2: 読点・句点で切った区間の内、対象の文字列を含む最初の区間から、対象の語を除いた物。"""
    segs, cur = [], []
    for t in toks:
        if t[5] in CUTS:
            segs.append(cur)
            cur = []
        else:
            cur.append(t)
    segs.append(cur)
    for s in segs:
        if target and target in "".join(x[5] for x in s):
            tt = {t[0] for t in target_tokens(s, target)}
            return [t for t in s if t[0] not in tt]
    return []


class Table:
    """語 → 状態の数え。読む時は、語ごとの状態の割合を足す。"""

    def __init__(self, examples):
        """examples = [(特徴の並び, 状態)]。"""
        self.c = {}
        self.states = sorted({y for _, y in examples})
        for fs, y in examples:
            for f in set(fs):
                self.c.setdefault(f, Counter())[y] += 1

    def read(self, fs):
        """→ (状態 / 手掛かり無し / 同点, 一致した語の数)。"""
        hit = [f for f in set(fs) if f in self.c]
        if not hit:
            return NO_CLUE, 0
        sc = Counter()
        for f in hit:
            n = sum(self.c[f].values())
            for s, k in self.c[f].items():
                sc[s] += k / n
        top = max(sc.values())
        best = [s for s in self.states if abs(sc[s] - top) < 1e-9]
        return (best[0] if len(best) == 1 else TIE), len(hit)


def golden_labels(ys):
    """確かめの世界: 状態の印を黄金比の歩みで並べ替える。"""
    if len(ys) < 2:
        return list(ys)
    p = G.golden_perm(len(ys))
    return [ys[int(p[i])] for i in range(len(ys))]


def measure(train, evals):
    """train・evals = [dict(ID, 題材, 文, 照会対象, 状態, 人の言い方, 文の語, 言い方の語)]。
    文の語 = その照会の文を語に切った物、言い方の語 = 人の「述語と後続表現」を語に切った物。
    → dict(条件ごと, 題材ごと, 行ごと, 確かめの世界, 学びの語の種類)。文・語・言い方は出さない（題材は番号で出す）。"""
    ex = [(feats(r["言い方の語"]), r["状態"]) for r in train]
    tab = Table(ex)
    null = Table([(f, y) for (f, _), y in zip(ex, golden_labels([y for _, y in ex]))])
    first_id = {}
    for r in evals:                                             # 題材の並び = その題材の照会の ID の、一番小さい物の順（研究担当の E01〜E06 の並びに合わせる）
        first_id[r["題材"]] = min(first_id.get(r["題材"], r["ID"]), r["ID"])
    topics = sorted(first_id, key=lambda d: (first_id[d], d))
    rows = []
    for r in evals:
        b = extract(r["文の語"], r["照会対象"])
        inputs = {CONDS[0]: feats(r["言い方の語"]), CONDS[1]: feats(b["言い方"]), CONDS[2]: feats(r["文の語"]), CONDS[3]: feats(segment(r["文の語"], r["照会対象"]))}
        gold_f = set(feats(r["言い方の語"]))
        rec = dict(題材の番号=topics.index(r["題材"]), 正解=r["状態"], 読み={}, 一致した語={}, 確かめの世界={},
                   B=dict(対象が見つかった=b["対象が見つかった"], 述語に着いた=b["述語に着いた"],
                          述語が合う=bool(b["述語"]) and b["述語"] in r["人の言い方"],
                          手掛かりを落としていない=gold_f <= set(inputs[CONDS[1]]),
                          落とした語の数=len(gold_f - set(inputs[CONDS[1]])), 余分な語の数=len(set(inputs[CONDS[1]]) - gold_f),
                          節の順が人の節位置と合う=(str(b["節の順"]) == str(r.get("節位置", "")).strip()) if str(r.get("節位置", "")).strip().isdigit() else None))
        for k, fs in inputs.items():
            rec["読み"][k], rec["一致した語"][k] = tab.read(fs)
            rec["確かめの世界"][k] = null.read(fs)[0]
        rows.append(rec)
    states = sorted({r["状態"] for r in evals})

    def summ(rs, k):
        got = [x["読み"][k] for x in rs]
        return {"照会": len(rs), "当たり": sum(g == x["正解"] for g, x in zip(got, rs)), "手掛かり無し": got.count(NO_CLUE), "同点": got.count(TIE),
                "状態ごとの当たり": {s: f"{sum(g == s for g, x in zip(got, rs) if x['正解'] == s)} / {sum(x['正解'] == s for x in rs)}" for s in states},
                "読み違いの行き先": dict(sorted(Counter(f"{x['正解']} → {g}" for g, x in zip(got, rs) if g != x["正解"]).items())),
                "確かめの世界の当たり": sum(x["確かめの世界"][k] == x["正解"] for x in rs)}

    by_sent = {}
    for r, x in zip(evals, rows):
        by_sent.setdefault((r["題材"], r["文"]), []).append(x)
    by_topic = {}
    for r, x in zip(evals, rows):
        by_topic.setdefault(r["題材"], []).append(x)
    half = len(topics) // 2
    groups = {"前の群（題材の番号 0〜%d）" % (half - 1): [x for x in rows if x["題材の番号"] < half], "後の群（題材の番号 %d〜%d）" % (half, len(topics) - 1): [x for x in rows if x["題材の番号"] >= half]}
    out = dict(学びの照会=len(train), 学びの語の種類=len(tab.c), 評価の照会=len(evals), 題材=len(topics), 条件ごと={})
    for k in CONDS:
        out["条件ごと"][k] = {"全部": summ(rows, k), "群ごと": {g: summ(rs, k) for g, rs in groups.items()},
                             "文の中の 2 照会が両方当たり": f"{sum(len(xs) == 2 and all(x['読み'][k] == x['正解'] for x in xs) for xs in by_sent.values())} / {sum(len(xs) == 2 for xs in by_sent.values())}",
                             "題材の全部の照会が当たり": f"{sum(all(x['読み'][k] == x['正解'] for x in xs) for xs in by_topic.values())} / {len(by_topic)}"}
    bs = [x["B"] for x in rows]
    a_ok = [x["読み"][CONDS[0]] == x["正解"] for x in rows]
    b_ok = [x["読み"][CONDS[1]] == x["正解"] for x in rows]
    out["B の分け"] = dict(対象が見つかった=sum(b["対象が見つかった"] for b in bs), 述語に着いた=sum(b["述語に着いた"] for b in bs), 述語が合う=sum(b["述語が合う"] for b in bs),
                         手掛かりを落としていない=sum(b["手掛かりを落としていない"] for b in bs), 述語が合い手掛かりも落としていない=sum(b["述語が合う"] and b["手掛かりを落としていない"] for b in bs),
                         A当たり_B外れ=sum(a and not b for a, b in zip(a_ok, b_ok)), A外れ_B当たり=sum(b and not a for a, b in zip(a_ok, b_ok)),
                         両方当たり=sum(a and b for a, b in zip(a_ok, b_ok)), 両方外れ=sum(not a and not b for a, b in zip(a_ok, b_ok)),
                         節位置が数か=all(b["節の順が人の節位置と合う"] is not None for b in bs), 節の順が人の節位置と合う=sum(bool(b["節の順が人の節位置と合う"]) for b in bs))
    out["行ごと"] = rows
    return out
