"""候補の範囲を「出発の行だけ／前後 1 行ずつ／既に読んだ全体」に広げた時、正解の関係が候補に入るかと、競合に負けるかを分けて見る診断（研究担当 #1485・#1487、測る側の claude、1 回）。

  python tools/kotoyui_ask_relation_scope_run.py --article 記事.json --questions 問い.json --out 出力.json

本体も恒久の記憶も変えない。乱数なし。答えは作らない: 回答はどの問いも「未測定」。正解の関係の表は読まない（正解の候補の数 K と K／N は、出力を固めた後の照らしで別に出す）。
候補の作り方・語・役・3 つの方式・順位の付け方は、kotoyui_ask_relation_pick_run（594 節）と同じ物をそのまま使う。束は孫まで（深さの限り有り）。
出発 = 章読みの検索（問いの波）の 1 位の行。3 つの範囲で同じ。
範囲（入れ子）: 出発の行だけ ⊂ 前後 1 行ずつ（記事の端では片側だけ）⊂ 既に読んだ全体（記事の全部の行）。
候補の名 = (行, 述語の位置)。点は候補ごとに 1 度だけ付ける（範囲に依らない）。波の記号は 1 組を 3 つの範囲で共通に使う（範囲ごとに振り直すと、同じ候補の波の点が雑音で変わる為）。
範囲ごとに出す物: 候補の数 N、方式ごとの首位（同点の数 T）、全部の候補が 0 点か、首位の違い（594 節の 3 つ）、候補ごとの順位。
既に決まっている分（作りから出る。根拠に数えない）: 出発の行は同じ。範囲は入れ子なので、範囲に入る候補は減らない。共通の候補の点は変わらない。共通の候補の順位は、広げると同じか下がるだけ。
広げて首位が良く成るのは、新たに入った候補が首位を取った時だけ。同じ事が何度も書かれていても、候補ごとに点を付けるので点は足されない（繰り返しは照らしで数えるだけ）。
対（v1、600 節。研究担当 #1490）: 首位を決めた後で、首位の候補ごとに、同じ行の中で原文の掛かりが直につながる別の述語の候補（その述語の一番近い上の述語か、一番近い下の述語。束の接続の欄から取る。孫までの道に限る）を 1 段だけ対にして出す。
  元の首位と点は変えない。同点の首位は全部残し、どれにも対を付ける。対の点は足さない（読むだけ）。対は平らな一致と役つき一致の首位に付け、波には付けない（波は役つきの同点を雑音で割るだけなので）。
  出す物: 首位の候補の数 T、対の数 P、対ごとの元と先の位置・向き（上／下）・掛かり方。単なる隣の文や、全候補の合算ではない。対は 1 つの行の中だけ。
既に決まっている分（対）: 首位と点は変わらない。対を足すと読める語は増えるだけ。首位が誤りなら、対では直らない。
手で置いた値: 594 節の物（述語の決まり、除く品詞、否定の語 2 つ、孫まで、次元、点 = 一番大きい値）と、前後 = 各 1 行。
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

import kotoyui_ask_relation_pick_run as P  # noqa: E402

VERSION = "候補の範囲の診断 v1"  # v1（600 節）: 首位を決めた後で、原文の掛かりで直につながる別の述語を 1 段だけ対にして出す（点と首位は変えない）
SCOPES = ("出発の行だけ", "前後 1 行ずつ", "既に読んだ全体")
SPAN = 1
UNMEASURED = P.UNMEASURED


def rows_of(n, k):
    """出発の行 k → 範囲ごとの行（入れ子）。"""
    near = [j for j in range(k - SPAN, k + SPAN + 1) if 1 <= j <= n]
    return {SCOPES[0]: [k], SCOPES[1]: near, SCOPES[2]: list(range(1, n + 1))}


def pairs_of(per_row):
    """行ごとの束 → 候補 (行, 述語の位置) ごとの、1 段で直につながる別の述語の候補。接続の「下」の欄を両側から読む。"""
    out = {}
    for r, bs in per_row.items():
        for b in bs:
            for link in b["接続"]:
                if link["向き"] != "下":
                    continue
                up, down = (r, b["述語の位置"]), (r, link["位置"])
                out.setdefault(up, []).append(dict(相手=list(down), 向き="下", 掛かり方=link["掛かり方"]))
                out.setdefault(down, []).append(dict(相手=list(up), 向き="上", 掛かり方=link["掛かり方"]))
    return out


def one(q, k, n, per_row, q_bundles, W, pairs=None):
    cands = [(r, b) for r in range(1, n + 1) for b in per_row[r]]
    pts = {(r, b["述語の位置"]): P.scores(q_bundles, b, W) for r, b in cands}
    info = {(r, b["述語の位置"]): dict(行=r, 述語の位置=b["述語の位置"], 述語=b["述語"], 大きさ=b["大きさ"], 点=pts[(r, b["述語の位置"])],
                                    合った語=P.matched(q_bundles, b)) for r, b in cands}
    out = dict(問い=q["id"], 回答=UNMEASURED, 出発の行=k, 問いの束=q_bundles, 問いの語の数=len({w for b in q_bundles for w in P.flat(b)}), 候補=[info[c] for c in info], 範囲={})
    for s, rows in rows_of(n, k).items():
        names = [c for c in info if c[0] in rows]
        ranks = {m: P.rank([pts[c][m] for c in names]) for m in P.MODES}
        top = {m: [list(c) for i, c in enumerate(names) if ranks[m][i] == 1] for m in P.MODES}
        best = {m: max([pts[c][m] for c in names], default=0) for m in P.MODES}
        pair = {m: [dict(首位=c, 対=(pairs or {}).get(tuple(c), [])) for c in top[m]] for m in P.MODES[:2]}
        out["範囲"][s] = dict(行=rows, 対=pair, 対の数={m: sum(len(x["対"]) for x in pair[m]) for m in pair}, 候補の数=len(names), 順位={m: [[c[0], c[1], ranks[m][i]] for i, c in enumerate(names)] for m in P.MODES},
                             首位=top, 首位の同点の数={m: len(top[m]) for m in P.MODES}, 首位の点=best,
                             全部が零点={m: bool(names) and best[m] <= 0 for m in P.MODES[:2]},
                             首位の違い=P.top_diff({m: [tuple(c) for c in top[m]] for m in P.MODES}))
    return out


def run(parse, article, questions):
    import i49zzzzz_shiori_chapter as SC
    sents, work = list(article["文"]), str(article["記事"])
    n = len(sents)
    state = SC.new_state("\n".join(sents), work)
    SC.read_next(state, [dict(章=1, 段落=[dict(番号=1, 文=sents)])])
    per_row = {k: P.bundles(parse(sents[k - 1])) for k in range(1, n + 1)}
    starts = {q["id"]: int(SC.ranked(state, q["q"], P.START)[0][0].split(".")[-1]) for q in questions}
    q_b = {q["id"]: P.bundles(parse(q["q"])) for q in questions}
    W = P.Waves(P.symbols_of([b for q in questions for b in q_b[q["id"]]] + [b for k in per_row for b in per_row[k]]))
    pairs = pairs_of(per_row)
    res = [one(q, starts[q["id"]], n, per_row, q_b[q["id"]], W, pairs) for q in questions]
    outside = tuple(article.get("中身でない行") or ())
    return dict(版=VERSION, 方式=list(P.MODES), 範囲=list(SCOPES), 記事=article["記事"], 文の数=n, 次元=P.DIMS, 記号の数=len(W.index),
                中身でない行=list(outside), 行ごとの候補=per_row, 問いごと=res,
                数え=dict(出発の行=starts, 問いの語の数={r["問い"]: r["問いの語の数"] for r in res},
                        候補の数={r["問い"]: {s: v["候補の数"] for s, v in r["範囲"].items()} for r in res},
                        首位の同点の数={r["問い"]: {s: v["首位の同点の数"] for s, v in r["範囲"].items()} for r in res},
                        対の数={r["問い"]: {s: v["対の数"] for s, v in r["範囲"].items()} for r in res},
                        対の在る候補の数=len(pairs), 候補の全部の数=sum(len(v) for v in per_row.values()),
                        全部が零点={r["問い"]: {s: v["全部が零点"] for s, v in r["範囲"].items()} for r in res},
                        首位={r["問い"]: {s: v["首位"] for s, v in r["範囲"].items()} for r in res},
                        首位の違い={r["問い"]: {s: v["首位の違い"] for s, v in r["範囲"].items()} for r in res},
                        候補の無い行=[k for k in per_row if not per_row[k]], 回答={r["問い"]: r["回答"] for r in res}))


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
    o.write((json.dumps(dict(記事=res["記事"], 文の数=res["文の数"], 記号の数=res["記号の数"], 数え=res["数え"]), ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
