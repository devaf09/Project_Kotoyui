"""同じ文の中の「どの関係を使うか」を、3 つの方式で順位づけて比べる診断（研究担当 #1475・#1477、測る側の claude、1 回）。

  python tools/kotoyui_ask_relation_pick_run.py --article 記事.json --questions 問い.json --out 出力.json

本体も恒久の記憶も変えない。乱数なし。答えは作らない: 回答はどの問いも「未測定」。候補が首位に成る事は、答えを取れる事ではない。正解の関係の表は読まない（照らしは出力を固めた後に別の手順）。
材料は外のファイルから渡す（道具の中に文を持たない）。記事 = {"記事": 番号, "文": [文, ...]}、問い = [{"id":…, "q":…}, …]（593 節までと同じ物）。
出発 = 章読みの検索（問いの波）の 1 位の行。その行を原文から解析し直し、候補を作る。
候補 = 述語 1 つと、直属の語と、その子（孫）まで。別の述語の中へは広げない（別の述語は、位置と掛かり方だけを「接続」に残す。候補どうしが同じ文全体を持たない為）。
述語と見る物（手で置いた決まり。全方式で共通）: 品詞が VERB・ADJ の語、cop の子を持つ語（名詞で終わる文の頭）、文の頭（ROOT）。ただし自分の掛かり方が aux・cop・fixed・compound・amod の語は述語に数えない（「〜である」の「ある」を別の述語にしない為。名詞の前に付く形容詞は、語 1 つだけの候補を増やし、元の束から抜けるので、ただの語として束に残す）。
語（全方式で共通）: 見出し語。記号と、助詞・接続の語（PUNCT・SYM・ADP・SCONJ・CCONJ・PART）は除く。助動詞と、掛かり方が fixed の語（「〜である」の「ある」など、文の形を作る語）も除く。ただし否定の語（見出し語が ない・ぬ。既存の読みの決まりと同じ）だけは残す。形の語を残すと、過去の「た」や「ある」が中身の違う文どうしで合い、平らな一致だけが作りで不利に成る（流す前の照合で、自作の文で分かった）。尋ねる語（何・誰など）も除かない（どの方式でも同じく、合わないだけ）。
役（人は渡さない。解析の掛かり方をそのまま使う）: 述語自身 = 「述語」、直属の語 = 掛かり方、孫 = 親の掛かり方 > 自分の掛かり方（直属と孫を区別する）。
問いの側も同じ作りで束にする（問いの述語が複数なら全部）。候補の点 = 問いの束のどれかとの点の一番大きい値。
比べる 3 つ:
  平らな一致     : 見出し語の集まりどうしの、重なりの数。役は見ない。
  役つき一致     : (役, 見出し語) の組の集まりどうしの、重なりの数。
  記号の波の結合 : 役の波と語の波を掛け合わせて（位相を足して）足した束どうしの内積の実部 ÷ 次元（既存の i49zzzs_bind_state.waves。語と役は記号ごとに別の波）。
                   作りから、役つき一致の数 + 他の組からの雑音に成る。2 つの点を並べて出す（ずれが雑音か中身かを見る為）。
候補ごとに、合った語の内訳（平ら・役つき）を出す。
首位の違いは 3 つに分けて数える: (ア) 平らな一致と役つき一致で首位が違う。(イ) 波が、役つき一致の同点の首位を割っただけ（雑音。中身の差に数えない）。(ウ) 波の首位に、役つき一致の首位でない候補が入った。
順位 = 点の大きい順。同点は同じ順位（順位を割らない）。束の大きさでは割らない（大きさは並べて出すだけ）。重み・閾値は無い。
深さの対照（v2、596 節）: 束の「孫まで」を無くし、各語を一番近い上の述語までの道で束に残す（別の述語の境では止める。どの語が合うかには依らない）。問いだけ／本文だけ／双方／既存 の 4 条件を 1 回で出す。条件ごとに波の記号を振り直すので、既存の条件の点は v1 と同じに成る。
偶然の目安 = 出発の行の候補の数 n に対して 1／n。候補が 1 つだけの行、同点の首位は、別に数える。
既に決まっている分（作りから出る。根拠に数えない）: 役つき一致 ≦ 平らな一致（同じ語が 2 つの役で合う時を除く）。記号の波の点 ≒ 役つき一致。
手で置いた値: 出発 = 問いの波の 1 位、述語の決まり、除く品詞、否定の語 2 つ、孫まで、次元 = 1024、点 = 一番大きい値。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))

VERSION = "同じ文の中の関係の順位づけの診断 v2"  # v2（596 節）: 深さの限りを外す対照。問いだけ／本文だけ／双方／既存 の 4 条件を 1 回で出す。v1: 流す前の直し。形の語を除く（否定は残す）。amod は述語に数えない。首位の違いを 3 つに分ける。合った語の内訳
MODES = ("平らな一致", "役つき一致", "記号の波の結合")
START = "問いの波"
PRED_POS = ("VERB", "ADJ")
NOT_PRED = ("aux", "cop", "fixed", "compound", "amod")
NEG = ("ない", "ぬ")
CONDS = (("既存", False, False), ("問いだけ深さを外す", True, False), ("本文だけ深さを外す", False, True), ("双方で深さを外す", True, True))
DIFF = ("平らと役つきで違う", "波が役つきの同点を割っただけ", "波が役つきの首位でない候補を入れた")
DROP = ("PUNCT", "SYM", "ADP", "SCONJ", "CCONJ", "PART")
SELF = "述語"
DIMS = 1024
UNMEASURED = "未測定"


def is_pred(t, toks):
    """語 t が述語か。語 = (番号, 見出し語, 品詞, 掛かる先, 掛かり方, 表の形)。"""
    if t[4] in NOT_PRED or t[2] in ("PUNCT", "SYM"):
        return False
    return t[2] in PRED_POS or t[4] == "ROOT" or any(c[3] == t[0] and c[4] == "cop" for c in toks)


def kept(t):
    """語として束に残すか（全方式で共通）。否定の語は残す。記号・助詞・接続の語・ほかの助動詞・fixed の語は除く。"""
    if t[1] in NEG and t[2] == "AUX":
        return True
    return t[2] not in DROP and t[2] != "AUX" and t[4] != "fixed"


def bundles(toks, deep=False):
    """解析の語の並び → 候補の束の並び。束 = 述語 + その述語が一番近い上の述語である語。別の述語へは広げず、接続だけ残す。
    deep=False: 述語からの道が 2 段（直属と孫）まで。deep=True: 深さの限りを置かない（v2。どの語が合うかには依らない）。
    役 = 述語からその語までの道の掛かり方（除いた語の掛かり方も道に残す）。"""
    by = {t[0]: t for t in toks}
    preds = {t[0] for t in toks if is_pred(t, toks)}
    out = {i: dict(述語の位置=i, 述語=by[i][1], 述語の品詞=by[i][2], 語=[dict(位置=i, 原形=by[i][1], 品詞=by[i][2], 役=SELF, 段=0)], 接続=[]) for i in sorted(preds)}
    for t in toks:
        if t[0] in preds and t[3] in by:
            out[t[0]]["接続"].append(dict(位置=t[3], 向き="上", 掛かり方=t[4]))
        path, cur, seen = [], t, set()
        while cur[3] in by and cur[0] not in seen:
            seen.add(cur[0])
            path.append(cur[4])
            cur = by[cur[3]]
            if cur[0] in preds:
                break
        if cur[0] not in preds or cur[0] == t[0] or not path or (not deep and len(path) > 2):
            continue
        role = ">".join(reversed(path))
        if t[0] in preds:
            out[cur[0]]["接続"].append(dict(位置=t[0], 向き="下", 掛かり方=role))
        elif kept(t):
            out[cur[0]]["語"].append(dict(位置=t[0], 原形=t[1], 品詞=t[2], 役=role, 段=len(path)))
    for b in out.values():
        b["大きさ"] = len(b["語"])
    return [out[i] for i in sorted(out)]


def outside(toks, bs):
    """束に残す語のうち、どの束にも入らなかった語の数と、残す語の全部の数。"""
    inside = {w["位置"] for b in bs for w in b["語"]}
    keep = [t for t in toks if kept(t) or is_pred(t, toks)]
    return dict(残す語=len(keep), 束の外=sum(1 for t in keep if t[0] not in inside))


def flat(b):
    return {w["原形"] for w in b["語"]}


def roled(b):
    return {(w["役"], w["原形"]) for w in b["語"]}


class Waves:
    """記号（語・役）ごとの波。出て来た順に番号を振る（乱数なし）。"""

    def __init__(self, symbols, dims=DIMS):
        import i49zzzs_bind_state as BS
        self.index = {s: i for i, s in enumerate(symbols)}
        self.table = BS.waves(max(len(symbols), 1), dims)
        self.dims = dims

    def bundle(self, b):
        import numpy as np
        v = np.zeros(self.dims, dtype=np.complex128)
        for role, word in sorted(roled(b)):
            v += self.table[self.index[("役", role)]] * self.table[self.index[("語", word)]]
        return v

    def score(self, a, b):
        import numpy as np
        return round(float(np.real(np.vdot(self.bundle(a), self.bundle(b))) / self.dims), 4)


def symbols_of(all_bundles):
    seen = []
    for b in all_bundles:
        for role, word in sorted(roled(b)):
            for s in (("役", role), ("語", word)):
                if s not in seen:
                    seen.append(s)
    return seen


def scores(q_bundles, cand, W):
    """候補 1 つの、方式ごとの点（問いの束のどれかとの一番大きい値）。"""
    if not q_bundles:
        return {m: 0 for m in MODES}
    return {MODES[0]: max(len(flat(q) & flat(cand)) for q in q_bundles),
            MODES[1]: max(len(roled(q) & roled(cand)) for q in q_bundles),
            MODES[2]: max(W.score(q, cand) for q in q_bundles)}


def matched(q_bundles, cand):
    """合った語の内訳（問いの束のどれかと合った物の全部）。"""
    f, r = set(), set()
    for q in q_bundles:
        f |= flat(q) & flat(cand)
        r |= roled(q) & roled(cand)
    return dict(平ら=sorted(f), 役つき=sorted(list(x) for x in r))


def top_diff(top):
    """方式ごとの首位 → 首位の違いの種類（DIFF のどれか。無ければ空）。"""
    f, r, w = (set(top[m]) for m in MODES)
    out = []
    if f != r:
        out.append(DIFF[0])
    if w != r:
        out.append(DIFF[1] if w < r else DIFF[2])
    return out


def rank(values):
    """点の並び → 順位（大きい順。同点は同じ順位）。"""
    return [1 + sum(1 for v in values if v > x) for x in values]


def paths(q_bundles, cand):
    """役つきで合った語と、平らにだけ合った語の、道の長さ（役の効き目と道の長さの違いを分けて見る為）。"""
    r = set()
    for q in q_bundles:
        r |= roled(q) & roled(cand)
    role_words = {w for _, w in r}
    flat_only = set()
    for q in q_bundles:
        flat_only |= (flat(q) & flat(cand)) - role_words
    depth = lambda b, word: sorted({w["段"] for w in b["語"] if w["原形"] == word})  # noqa: E731
    return dict(役つきで合った道の長さ=sorted(x.count(">") + (0 if x == SELF else 1) for x, _ in r),
                平らにだけ合った語=[dict(原形=w, 本文の段=depth(cand, w), 問いの段=sorted({d for q in q_bundles for d in depth(q, w)})) for w in sorted(flat_only)])


def one(q, k, cands, q_bundles, W):
    pts = [scores(q_bundles, c, W) for c in cands]
    ranks = {m: rank([p[m] for p in pts]) for m in MODES}
    rows = [dict(述語の位置=c["述語の位置"], 述語=c["述語"], 大きさ=c["大きさ"], 点=pts[i], 順位={m: ranks[m][i] for m in MODES}, 合った語=matched(q_bundles, c), 道=paths(q_bundles, c)) for i, c in enumerate(cands)]
    top = {m: [r["述語の位置"] for r in rows if r["順位"][m] == 1] for m in MODES}
    return dict(問い=q["id"], 回答=UNMEASURED, 出発の行=k, 候補の数=len(cands), 偶然の目安=round(1 / len(cands), 4) if cands else None,
                問いの束=q_bundles, 候補=rows, 首位=top, 首位が同点={m: len(top[m]) > 1 for m in MODES},
                首位の違い=top_diff(top),
                波と役つきのずれ=[round(p[MODES[2]] - p[MODES[1]], 4) for p in pts])


def run(parse, article, questions):
    import i49zzzzz_shiori_chapter as SC
    sents, work = list(article["文"]), str(article["記事"])
    state = SC.new_state("\n".join(sents), work)
    SC.read_next(state, [dict(章=1, 段落=[dict(番号=1, 文=sents)])])
    row_toks = {k: parse(sents[k - 1]) for k in range(1, len(sents) + 1)}
    starts = {q["id"]: int(SC.ranked(state, q["q"], START)[0][0].split(".")[-1]) for q in questions}
    q_toks = {q["id"]: parse(q["q"]) for q in questions}
    conds = {}
    for name, q_deep, r_deep in CONDS:
        per_row = {k: bundles(row_toks[k], r_deep) for k in row_toks}
        q_b = {i: bundles(q_toks[i], q_deep) for i in q_toks}
        W = Waves(symbols_of([b for q in questions for b in q_b[q["id"]] + per_row[starts[q["id"]]]]))
        res = [one(q, starts[q["id"]], per_row[starts[q["id"]]], q_b[q["id"]], W) for q in questions]
        gaps = [abs(g) for r in res for g in r["波と役つきのずれ"]]
        conds[name] = dict(問いの深さを外す=q_deep, 本文の深さを外す=r_deep, 記号の数=len(W.index), 行ごとの候補=per_row, 問いごと=res,
                           数え=dict(候補の数={r["問い"]: r["候補の数"] for r in res}, 候補が一つだけの問い=[r["問い"] for r in res if r["候補の数"] == 1],
                                   問いの束が無い問い=[r["問い"] for r in res if not r["問いの束"]],
                                   首位={r["問い"]: r["首位"] for r in res}, 首位が同点の問い={m: [r["問い"] for r in res if r["首位が同点"][m]] for m in MODES},
                                   首位の違い={d: [r["問い"] for r in res if d in r["首位の違い"]] for d in DIFF},
                                   波と役つきのずれの一番大きい値=max(gaps) if gaps else 0,
                                   問いの語の脱落={i: outside(q_toks[i], q_b[i]) for i in q_toks},
                                   出発の行の語の脱落={q["id"]: outside(row_toks[starts[q["id"]]], per_row[starts[q["id"]]]) for q in questions},
                                   出発の行の束の大きさ={q["id"]: [b["大きさ"] for b in per_row[starts[q["id"]]]] for q in questions},
                                   回答={r["問い"]: r["回答"] for r in res}))
    base = conds[CONDS[0][0]]
    moved = {name: [r["問い"] for r, b in zip(c["問いごと"], base["問いごと"]) if r["首位"] != b["首位"]] for name, c in conds.items() if name != CONDS[0][0]}
    return dict(版=VERSION, 方式=list(MODES), 条件=[c[0] for c in CONDS], 記事=article["記事"], 文の数=len(sents), 次元=DIMS,
                出発の行=starts, 条件ごと=conds, 既存から首位が動いた問い=moved)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--article", required=True)
    ap.add_argument("--questions", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    article = json.load(open(a.article, encoding="utf-8"))
    questions = json.load(open(a.questions, encoding="utf-8"))
    res = run(KP.make(), article, questions)
    res["材料の sha256"] = {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("記事", a.article), ("問い", a.questions))}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    o.write((json.dumps(dict(記事=res["記事"], 文の数=res["文の数"], 出発の行=res["出発の行"], 既存から首位が動いた問い=res["既存から首位が動いた問い"],
                             数え={k: v["数え"] for k, v in res["条件ごと"].items()}), ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
