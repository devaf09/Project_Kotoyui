"""I49zzzt 段 2: 本物の本（青空文庫）で、取り外せる資料の記録の比べ役を作る。章の分かる本を選ぶ、問いを機械的に作る、平らな検索で引く。

本文はリポジトリにも掲示板にも出さない（PC の中だけ）。外に出すのは、本・章・行の番号の一覧と数だけ。
ここに有る物:
  parse_book(text)      青空文庫の元の形（ルビ《》、注記［＃…］）から、章（大見出し・中見出しの注記）と行（。！？ と改行で切った文）を取る。
  pick_books(cands, n)  章と行の数が決まった幅に入る本から、黄金比の歩みで n 冊選ぶ（乱数は使わない）。
  words_of(line)        問いの材料の「語」: 漢字かカタカナが 2 文字以上続く所（解析器も辞書も使わない。問いを作るためだけの切り方）。
  make_queries(lines)   行を黄金比の歩みで選び、その行の語 1 つ・2 つの問いを作る。正解は、その語を全部含む行の集合（同じ表記の問い）。
                        語は、棚の中で出る行の数（1 行だけ・2〜10 行・11 行以上）で分けて集計する。
  FlatIdf / FlatWords   比べ役を 2 つ足した物: 数えに珍しさの重み、同じ語の数（文字列探し）。
  flat_counts / flat_waves   平らな検索（比べ役）。全部の行と 1 つずつ比べる。文字 2 つ組の数えの近さ / 文字 2 つ組の波の和の位相（I49zzzs の text_key）の近さ。
  order_pairs / order_summary   語の順が要る問いの材料（同じ 2 語が、両方の順で出る行）を数える。
  evaluate(...)         正解の集合の一番上の順位（1 位・10 位以内・順位の逆数の平均）、1 位が同じ本の別の章だった割合、別の本だった割合、1 問あたりの時間、保存量。
手で置いた物: 章 5〜40、行 300〜4,000、章ごと 5 行以上、行は 4〜120 文字、問いの数、語の出る行の数の境（1・10）、次元。
"""
from __future__ import annotations

import re
import time
from collections import Counter

import numpy as np

import i49zzzs_bind_state as M

PHI = M.PHI
RUBY = re.compile(r"《[^》]*》")
NOTE = re.compile(r"［＃[^］]*］")
GAIJI = re.compile(r"※［[^］]*］")
HEAD = re.compile(r"［＃「([^」]*)」は(大|中)見出し］")
SPLIT = re.compile(r"(?<=[。！？])|\n")
WORD = re.compile(r"[一-龥々]{2,}|[ァ-ヴー]{2,}")
CHAPTERS = (5, 40)
LINES = (300, 4000)
MIN_CHAPTER = 5
LINE_LEN = (4, 120)
BANDS = (("1 行だけ", 1, 1), ("2〜10 行", 2, 10), ("11 行以上", 11, 10 ** 9))


def decode(b):
    for enc in ("utf-8-sig", "cp932"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("cp932", errors="ignore")


def parse_book(text):
    """→ [(章の題, [行, ...]), ...]。見出しの注記より前の文は「（前書き）」の章にする。見出しの行その物は本文に入れない。"""
    text = text.replace("\r\n", "\n")
    parts = text.split("-------------------------------------------------------")
    if len(parts) >= 3:
        text = parts[2]
    text = text.split("\n底本：")[0]
    chapters, cur = [], ("（前書き）", [])
    for raw in text.split("\n"):
        m = HEAD.search(raw)
        if m:
            if cur[1]:
                chapters.append(cur)
            cur = (m.group(1).strip(), [])
            continue
        s = NOTE.sub("", RUBY.sub("", GAIJI.sub("", raw)).replace("｜", ""))
        for sent in SPLIT.split(s):
            sent = (sent or "").strip().strip("　")
            if LINE_LEN[0] <= len(sent) <= LINE_LEN[1]:
                cur[1].append(sent)
    if cur[1]:
        chapters.append(cur)
    return chapters


def fits(chapters):
    n = sum(len(c[1]) for c in chapters)
    real = [c for c in chapters if c[0] != "（前書き）"]
    return CHAPTERS[0] <= len(real) <= CHAPTERS[1] and LINES[0] <= n <= LINES[1] and all(len(c[1]) >= MIN_CHAPTER for c in real)


def pick_books(names, n):
    """名前の順に並べた候補から、黄金比の歩みで n 個（重ならない様に）。"""
    names = sorted(names)
    out, i = [], 1
    while len(out) < min(n, len(names)):
        x = names[int((i * PHI * len(names)) % len(names))]
        if x not in out:
            out.append(x)
        i += 1
    return out


def flatten(books):
    """books: {本の名前: [(章の題, [行])]} → [(本, 章の番号, 行の番号, 文)]（行の番号は本の中の通し）。"""
    rows = []
    for b in sorted(books):
        k = 0
        for c, (_, lines) in enumerate(books[b]):
            for ln in lines:
                rows.append((b, c, k, ln))
                k += 1
    return rows


def words_of(line):
    return WORD.findall(line)


def make_queries(rows, n=200):
    """→ [dict(問い=[語], 元の行=番号, 正解=行の番号の集合, 帯=語の出る行の数の帯, 語の数=1 か 2)]。行は黄金比の歩みで選ぶ。"""
    where = {}
    for i, (_, _, _, ln) in enumerate(rows):
        for w in set(words_of(ln)):
            where.setdefault(w, set()).add(i)
    band = lambda df: next(nm for nm, lo, hi in BANDS if lo <= df <= hi)
    out, seen, i = [], set(), 1
    while len(out) < n and i <= 20 * n:
        r = int((i * PHI * len(rows)) % len(rows))
        i += 1
        ws = sorted(set(words_of(rows[r][3])), key=lambda w: (len(where[w]), w))
        if r in seen or not ws:
            continue
        seen.add(r)
        k = len(out) % 3                       # 珍しい語 1 つ / よく出る語 1 つ / 2 語
        if k == 0:
            q = [ws[0]]
        elif k == 1:
            q = [ws[-1]]
        else:
            if len(ws) < 2:
                continue
            q = [ws[0], ws[-1]]
        truth = set.intersection(*(where[w] for w in q))
        out.append(dict(問い=q, 元の行=r, 正解=truth, 帯=band(len(truth)), 語の数=len(q)))
    return out


def grams(text, n=2):
    t = "".join(text.split())
    return Counter(t[i:i + n] for i in range(len(t) - n + 1))


class FlatCounts:
    """平らな検索・数え: 行ごとの文字 2 つ組の数えを全部持ち、問いの数えとの近さ（cos）で並べる。"""
    name = "平ら・文字 2 つ組の数え"

    def __init__(self, rows):
        self.g = [grams(ln) for _, _, _, ln in rows]
        self.norm = [float(np.sqrt(sum(v * v for v in g.values()))) or 1.0 for g in self.g]
        self.size = sum(len(g) for g in self.g)          # 持っている（組, 数）の個数

    def scores(self, query):
        q = grams(" ".join(query)) if len(query) == 1 else sum((grams(w) for w in query), Counter())
        qn = float(np.sqrt(sum(v * v for v in q.values()))) or 1.0
        return np.asarray([sum(v * g.get(k, 0) for k, v in q.items()) / (qn * n) for g, n in zip(self.g, self.norm)], dtype=np.float32)

    def storage(self):
        return dict(単位="組と数の対", 数=self.size)


class FlatIdf(FlatCounts):
    """平らな検索・数えに珍しさの重み: 文字 2 つ組ごとに log(行の数 ÷ その組を持つ行の数) を掛けてから cos（重みは棚から数える。手で置く値は無い）。"""
    name = "平ら・文字 2 つ組の数え（珍しさの重み）"

    def __init__(self, rows):
        super().__init__(rows)
        df = Counter(k for g in self.g for k in g)
        n = len(self.g)
        self.idf = {k: float(np.log(n / v)) for k, v in df.items()}
        self.g = [{k: v * self.idf[k] for k, v in g.items()} for g in self.g]
        self.norm = [float(np.sqrt(sum(v * v for v in g.values()))) or 1.0 for g in self.g]

    def scores(self, query):
        q0 = sum((grams(w) for w in query), Counter())
        q = {k: v * self.idf[k] for k, v in q0.items() if k in self.idf}
        qn = float(np.sqrt(sum(v * v for v in q.values()))) or 1.0
        return np.asarray([sum(v * g.get(k, 0) for k, v in q.items()) / (qn * n) for g, n in zip(self.g, self.norm)], dtype=np.float32)


class FlatWords:
    """平らな検索・同じ語: 問いの語（words_of）の内、行にそのまま入っている語の数（文字列探し。比べ役）。"""
    name = "平ら・同じ語の数"

    def __init__(self, rows):
        self.lines = [ln for _, _, _, ln in rows]

    def scores(self, query):
        ws = sorted({w for q in query for w in words_of(q)})
        return np.asarray([sum(w in ln for w in ws) for ln in self.lines], dtype=np.float32)

    def storage(self):
        return dict(単位="文字", 数=sum(len(ln) for ln in self.lines))


class FlatWaves:
    """平らな検索・波: 行ごとの鍵（文字 2 つ組の波の和の位相）を全部持ち、問いの鍵との近さで並べる。"""
    name = "平ら・波"

    def __init__(self, rows, dims=1024):
        self.dims = dims
        self.k = np.asarray([M.text_key(ln, dims) for _, _, _, ln in rows], dtype=np.complex64)

    def key(self, query):
        acc = np.zeros(self.dims, dtype=np.complex64)
        for w in query:
            t = "".join(w.split())
            for i in range(len(t) - 1):
                acc += M.gram_wave(t[i:i + 2], self.dims)
        return np.exp(1j * np.angle(acc)).astype(np.complex64) if np.any(acc) else np.ones(self.dims, dtype=np.complex64)

    def scores(self, query):
        return (np.real(self.k.conj() @ self.key(query)) / self.dims).astype(np.float32)

    def storage(self):
        return dict(単位="複素数（complex64）", 数=int(self.k.size))


def evaluate(index, rows, queries):
    """→ 全体と、帯ごと・語の数ごとの数。順位は、正解の集合の中で一番上の物（同点は悪い方に数える）。"""
    recs, t0 = [], time.perf_counter()
    for q in queries:
        sc = index.scores(q["問い"])
        best = max(sc[i] for i in q["正解"])
        rank = int(np.sum(sc >= best)) - int(sum(sc[i] == best for i in q["正解"])) + 1
        top = int(np.argmax(sc))
        src = rows[q["元の行"]]
        recs.append(dict(rank=rank, band=q["帯"], n=q["語の数"], hit=top in q["正解"],
                         other_chapter=(top not in q["正解"]) and rows[top][0] == src[0] and rows[top][1] != src[1],
                         other_book=(top not in q["正解"]) and rows[top][0] != src[0]))
    dt = (time.perf_counter() - t0) / max(len(queries), 1)

    def summ(rs):
        if not rs:
            return dict(問い=0)
        return dict(問い=len(rs), 一位=round(sum(r["hit"] for r in rs) / len(rs), 4), 十位以内=round(sum(r["rank"] <= 10 for r in rs) / len(rs), 4),
                    順位の逆数の平均=round(float(np.mean([1.0 / r["rank"] for r in rs])), 4),
                    一位が同じ本の別の章=round(sum(r["other_chapter"] for r in rs) / len(rs), 4), 一位が別の本=round(sum(r["other_book"] for r in rs) / len(rs), 4))

    out = dict(検索=index.name, 全体=summ(recs), 一問あたりの秒=round(dt, 5), 保存量=index.storage())
    out["帯ごと"] = {nm: summ([r for r in recs if r["band"] == nm]) for nm, _, _ in BANDS}
    out["語の数ごと"] = {f"{k} 語": summ([r for r in recs if r["n"] == k]) for k in (1, 2)}
    return out


def order_pairs(rows, adjacent=True):
    """語の順が要る問いの材料を数える。→ {(A, B): (A が先の行の番号の集合, B が先の行の番号の集合)}。両方の順が棚に有る組だけ（A < B の向きで 1 回）。
    adjacent=True なら、行の中で隣り合った語（words_of の並びで続いた 2 つ）だけ。False なら、同じ行の中の全部の 2 語。"""
    first = {}
    for i, (_, _, _, ln) in enumerate(rows):
        ws = words_of(ln)
        pairs = zip(ws, ws[1:]) if adjacent else ((ws[a], ws[b]) for a in range(len(ws)) for b in range(a + 1, len(ws)))
        for a, b in pairs:
            if a != b:
                first.setdefault((a, b), set()).add(i)
    return {(a, b): (first[(a, b)], first[(b, a)]) for (a, b) in first if a < b and (b, a) in first}


def order_summary(rows):
    """order_pairs の数だけ（本文は出さない）: 組の数、片方の順にしか出ない行を持つ組の数、行の数の合計、例（黄金比の歩みで選んだ組の語と行の数）。"""
    out = {}
    for name, adj in (("隣り合った語", True), ("同じ行の中の語", False)):
        op = order_pairs(rows, adj)
        keys = sorted(op)
        clean = [k for k in keys if op[k][0] - op[k][1] and op[k][1] - op[k][0]]       # どちらの順にも、その順だけの行が有る
        picks, i = [], 1
        while len(picks) < min(8, len(clean)):
            j = int((i * PHI * len(clean)) % len(clean))
            i += 1
            if clean[j] not in picks:
                picks.append(clean[j])
        out[name] = dict(両方の順が有る組=len(keys), その順だけの行が両方に有る組=len(clean), 行の合計=len(set().union(*[op[k][0] | op[k][1] for k in keys])) if keys else 0,
                         例=[dict(語=list(k), 先の順の行=len(op[k][0]), 逆の順の行=len(op[k][1])) for k in picks])
    return out


def without_book(rows, book):
    return [r for r in rows if r[0] != book]
