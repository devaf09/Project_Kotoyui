"""前の行の候補の接続 v0.1（研究担当 #907、道具の中だけ、通常入口は変えない）。

BOT の核。中身は核「語の性質」（語の性質の経験 v0.1）をそのまま通し、その上に 1 つだけ足す:
  核「語の性質」が、経験から「基準を要る語に基準が無い」と気づいて「何の◯◯？」と聞こうとした時だけ、
  その語が出た行の 1 つ前の行から、基準の候補（357 節の並べ方: 述語に直接付いた名詞と、その一段先の名詞）を集めて、聞き返しを具体的にする。
    候補 0（前の行が無い・名詞が無い）: 元のまま「何の◯◯？」
    候補 1: 「（候補）の◯◯？」
    候補 2: 「（候補）と（候補）のどちらの◯◯？」
    候補 3 以上: 「（候補）、（候補）、…のどれの◯◯？」
  どの場合も種類は保留のまま。断定しない。候補を選ばない（助詞・述語・経路で絞らない。並べる順は、直接の候補、次に一段先の候補）。
  経験が無ければ（気づかなければ）何もしない。同じ行に基準が明示されていれば、核「語の性質」が気づかないので、何もしない。
新しく保存する経験は無い（持ち越しは核「語の性質」のまま）。候補と経路は、返事の欄「前の行の候補」に記すだけ。
手で置いた値: 見るのは 1 つ前の行だけ。足すのは一段だけ。聞き返しの言い回し（上の 4 つ）。しきい値・語の表・助詞の表は無い。
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import kotoyui_bot as B  # noqa: E402
import kotoyui_base_candidate_run as C  # noqa: E402
import kotoyui_word_base_core as W  # noqa: E402

VERSION = "前の行の候補の接続 v0.1"
NAME = "語の性質＋前の行"


def question(cands, word):
    """候補の句の並び → 聞き返しの文。"""
    if not cands:
        return f"{W.WHAT}の{word}？"
    if len(cands) == 1:
        return f"{cands[0]}の{word}？"
    if len(cands) == 2:
        return f"{cands[0]}と{cands[1]}のどちらの{word}？"
    return "、".join(cands) + f"のどれの{word}？"


class PrevBaseCore(W.WordBaseCore):
    def day(self, mind, steps):
        new, out = super().day(mind, steps)
        lines, qi, res = [], 0, []
        for st in steps:
            if "行" in st:
                lines.append(st["行"])
            elif W.ASK not in st:
                r = dict(out[qi])
                qi += 1
                use = r.get("語の性質の使用")
                if use:
                    n, word = use["行"], use["語"]
                    d, s = C.line_candidates(n - 1, lines[n - 2], self.parse) if n >= 2 else ([], [])
                    cands, names = d + s, []
                    for c in cands:
                        if c["句"] not in names:
                            names.append(c["句"])
                    q = question(names, word)
                    r.update(返事=q, 聞き返し=q, 前の行の候補=dict(行=n - 1 if n >= 2 else None, 候補=cands, 句=names, 元の聞き返し=use and f"{W.WHAT}の{word}？"))
                else:
                    r.update(前の行の候補=None)
                res.append(r)
        return new, res


B.register(NAME, PrevBaseCore)


# ---- v0.2: 聞き返しへの返事を取り込み、その場で答え直し、候補の形の経験を残す（研究担当 #910、道具の中だけ） ----
VERSION2 = "前の行の候補の接続 v0.2"
NAME2 = "語の性質＋前の行＋答え直し"
FEATURES = ("述語", "係り方", "助詞", "経路")
KEEP = "基準の選ばれ方"


def shape(c):
    """候補 → 形（名詞の語は入れない）。"""
    return dict(述語=c["述語"], 係り方=c["係り方"], 助詞="".join(c["助詞"]) if isinstance(c["助詞"], list) else c["助詞"], 経路=c["経路"])


def overlap(a, b):
    """形どうしの重なり = 一致する欄の数 ÷ 欄の数（4）。"""
    return sum(a[k] == b[k] for k in FEATURES) / len(FEATURES)


def support(c, records):
    """候補の支持 = 経験ごとに、選ばれた形との重なりを足し、選ばれなかった形との重なりを引く。経験が無ければ 0。"""
    s = shape(c)
    return round(sum(overlap(s, r["選ばれた"]) if r["選ばれた"] else 0 for r in records)
                 - sum(overlap(s, x) for r in records for x in r["選ばれなかった"]), 4)


class PrevBaseCore2(PrevBaseCore):
    """v0.1 に 3 つ足す。
      取り込む: 自分の聞き返し（語 ◯◯、行 n）の後、次の問いまでの行に ◯◯ が「の」で係る語（基準）付きで出たら、行 n の ◯◯ の基準として持つ（今日だけ）。
      答え直す: 次の問いで同じ不足に当たったら、聞き返さずに「（基準）の◯◯」と答える（種類は回答。根拠は元の行と返事の行。相手が言った事をそのまま使う）。
      残す（keep=True の時だけ）: 日の終わりに、聞き返しの時の候補の形（述語・係り方・助詞・経路）を、選ばれた形と選ばれなかった形に分けて持ち越す。
        名詞の語は残さない。基準が候補に無ければ、選ばれた形は None。返事が無かった聞き返しは残さない。
      読み出す: 聞き返しを作る時、候補ごとに支持（support）を付けて記録する。返事の文は v0.1 のまま（支持で候補を選ばない・並べ替えない）。
    手で置いた値: 形の欄 4 つ（同じ重さ）、重なり = 一致の数 ÷ 4、選ばれた形は足し・選ばれなかった形は引く。しきい値は無い。
    """

    def __init__(self, parse=None, keep=True, **flags):
        super().__init__(parse=parse, **flags)
        self.keep = keep

    def new(self):
        return dict(super().new(), **{KEEP: []})

    def day(self, mind, steps):
        new, out = super().day(mind, steps)
        records = list(mind.get(KEEP, []))
        today = mind["循環"]["日"] + 1
        lines, qi, res, pending, solved, learned = [], 0, [], None, {}, []
        for st in steps:
            if "行" in st:
                lines.append(st["行"])
                if pending:
                    bs = [b for b in W.based(self.parse(st["行"]), pending["語"]) if b]
                    if bs:
                        solved[(pending["行"], pending["語"])] = dict(基準=bs[0], 返事の行=len(lines))
                        hit = [c for c in pending["候補"] if c["句"] == bs[0]]
                        learned.append(dict(日=today, 語=pending["語"], 選ばれた=shape(hit[0]) if hit else None,
                                            選ばれなかった=[shape(c) for c in pending["候補"] if c["句"] != bs[0]]))
                        pending = None
            elif W.ASK not in st:
                r = dict(out[qi])
                qi += 1
                use, pb = r.get("語の性質の使用"), r.get("前の行の候補")
                if use and (use["行"], use["語"]) in solved:
                    s = solved[(use["行"], use["語"])]
                    ans = f"{s['基準']}の{use['語']}"
                    r.update(返事=ans, 種類="回答", 聞き返し=None, 保留の理由=None,
                             答え直し=dict(基準=s["基準"], 元の行=use["行"], 返事の行=s["返事の行"]))
                    pending = None
                elif use:
                    cands = [dict(c, 支持=support(c, records)) for c in pb["候補"]]
                    r.update(前の行の候補=dict(pb, 候補=cands), 答え直し=None)
                    pending = dict(行=use["行"], 語=use["語"], 候補=pb["候補"])
                else:
                    r.update(答え直し=None)
                    pending = None
                res.append(r)
        new = dict(new, **{KEEP: records + (learned if self.keep else [])})
        return new, res

    def experience(self, mind):
        return dict(super().experience(mind), **{KEEP: mind.get(KEEP, [])})


B.register(NAME2, PrevBaseCore2)


# ---- v0.3: 候補の選び方を 3 通りで比べる（研究担当 #913、診断。道具の中だけ） ----
VERSION3 = "前の行の候補の接続 v0.3"
NAME3 = "語の性質＋前の行＋選び方"
ALL, DIFF, LIKE = "全部", "平均差", "類似"


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def scores(c, records):
    """候補 → (平均差, 類似)。類似 = 選ばれた形との重なりの平均。平均差 = 類似 − 選ばれなかった形との重なりの平均。"""
    s = shape(c)
    like = _mean([overlap(s, r["選ばれた"]) for r in records if r["選ばれた"]])
    unlike = _mean([overlap(s, x) for r in records for x in r["選ばれなかった"]])
    return round(like - unlike, 4), round(like, 4)


def choose(cands, records, mode):
    """候補（平均差・類似つき）→ 残す候補。全部 = そのまま。平均差 = 正の候補だけ（正が無ければ全部）。
    類似 = 類似が最高の候補（同点は全部。経験が無ければ全部）。"""
    if mode == ALL or not records or not cands:
        return list(cands)
    if mode == DIFF:
        kept = [c for c in cands if c["平均差"] > 0]
        return kept or list(cands)
    top = max(c["類似"] for c in cands)
    return [c for c in cands if c["類似"] == top]


class PrevBaseCore3(PrevBaseCore2):
    """v0.2 の聞き返しを作る所だけ変える: 候補ごとに 平均差 と 類似 を付け、mode の選び方で残した候補だけを挙げて聞く。
    どの選び方でも確かめる質問に留める（断定しない）。明示の回答、候補なしの「何の◯◯？」、答え直し、経験の残し方は v0.2 のまま
    （経験に残す時は、挙げた候補ではなく、集めた候補の全部を使う）。
    手で置いた値: v0.2 の物に加えて、平均（合計でなく）、平均差は 0 より大きい物を残す、類似は最高だけ。
    """

    def __init__(self, parse=None, mode=ALL, **flags):
        assert mode in (ALL, DIFF, LIKE), mode
        super().__init__(parse=parse, **flags)
        self.mode = mode

    def day(self, mind, steps):
        new, out = super().day(mind, steps)
        records = list(mind.get(KEEP, []))
        res = []
        for r in out:
            pb = r.get("前の行の候補")
            if pb and pb.get("候補") and not r.get("答え直し"):
                cands = []
                for c in pb["候補"]:
                    d, like = scores(c, records)
                    cands.append(dict(c, 平均差=d, 類似=like))
                kept, names = choose(cands, records, self.mode), []
                for c in kept:
                    if c["句"] not in names:
                        names.append(c["句"])
                q = question(names, r["語の性質の使用"]["語"])
                r = dict(r, 返事=q, 聞き返し=q, 前の行の候補=dict(pb, 候補=cands, 選び方=self.mode, 残した句=names))
            res.append(r)
        return new, res


B.register(NAME3, PrevBaseCore3)
