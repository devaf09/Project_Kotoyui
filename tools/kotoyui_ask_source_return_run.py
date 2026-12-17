"""検索の候補から元の文へ位置で戻ると、読み直しで何が増えるかの診断（研究担当 #1448・#1465・#1467、測る側の claude、1 回）。

  python tools/kotoyui_ask_source_return_run.py --article 記事.json --questions 問い.json --out 出力.json

本体も恒久の記憶も変えない。乱数なし。新しい波も閾値も無い。答えは作らない: 回答の機能が無いので、回答はどの問いも「未測定」（無出力を保留の成功に数えない）。採点の表は読まない。
材料は外のファイルから渡す（道具の中に文を持たない）。記事 = {"記事": 番号, "文": [文, ...]}（文は切り直さない。1 記事 = 1 章 1 段落。位置 = 記事.1.1.k）。問い = [{"id":…, "q":…}, …]。
使う部品（既存のまま）:
  章読み i49zzzzz_shiori_chapter : 索引（位置と文）と、問いでの検索（問いの波／文字の二つ組）。
  読み i49_ledger_entry.read     : 行の 物・先・元・実行・主な述語（主な述語 1 つだけ）。
  出来事の控え i49zzzzz_event_note.note : 行の述語の全部と、付いた名詞（係り方・助詞）、動詞の修飾が付いた名詞。
出発の候補（4 つの比べで共通）= 章読みの検索の 1 位の文（方式ごと。同点は本文の順 = 部品の決まり）。
比べる 4 つ（入れ子に成る。v2 で「控えだけ」を分けた: 控えの効き目と、原文へ戻る道の値打ちを分ける為）:
  読みだけ      : 出発の行の、読みの欄だけ（原文へ戻らない）。
  控えだけ      : 出発の行の、受けた時の控え（述語の全部と付いた名詞。原文へ戻らない）。
  元の行へ戻る  : 出発の位置で索引から原文を取り直し、解析し直して、掛かり・数の語・述語に付く語と、語の掛かりの全部を出す。
  前後も読む    : 元の行と、その前後各 1 文（既読の範囲。記事の端では片側だけ）を同じ様に出す。
位置の照合 = 索引の位置 記事.1.1.k の文と、材料の k 番目の文が、文字列として同じか。
読み直しで出す物（意味は決めない。解析の出力を並べるだけ）:
  述語の間の掛かり : 述語（動詞・形容詞）が別の語に掛かる時の、掛かり先・掛かり方・繋ぎの語（その述語に mark／case で付く語）。
  数の語           : 品詞が NUM の語と、その掛かり先（位置と見出し語）。
  述語に付く語     : 述語に掛かる語の全部（名詞に限らない。副詞など。記号・助詞・助動詞は除く）と、掛かり先の位置・掛かり方。控えは名詞だけを拾うので、591 節で副詞として掛かる日の語が落ちた。
  語の掛かりの全部 : 記号を除く全部の語の、位置・表の形・品詞・掛かり先の位置・掛かり方（選ばずに出す）。上の 3 つの絞った欄は述語を動詞・形容詞に限るので、名詞で終わる文（〜は…である）の主語と述べる語の組を落とす。落とし忘れを道具の為に「どこにも無い」と数えない為に足す（v3）。照らしでは「絞った欄に在る」と「全部の掛かりにだけ在る」を分ける。
材料に「中身でない行」（記事の中身でない断り書きの行の番号）が在れば、除かずに印だけ付ける（出発に成ったかを見分ける為。除くと手で置いた決まりに成る）。
どの関係が問いに「必要」かは道具は決めない。全部の行について出し、照らしは出力を固めた後に採点の表で別に行う。
偶然の当たりの目安: どの行から出発しても、各比べが開く行の集まりを「出発ごとの開く行」に出す（6 文の記事なら前後つきは 2〜3 文を開く）。
既に決まっている分（作りから出る。根拠に数えない）: 開く行の数は 読みだけ = 控えだけ = 元の行 ≦ 前後つき。控えの述語の数は読みの主な述語（1 つ）以上。同じ行を 2 度開く事は無い（反復 0）。
手で置いた値: 出発 = 1 位、前後 = 各 1 文、述語と見る品詞 = VERB・ADJ、繋ぎの語と見る掛かり方 = mark・case。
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

VERSION = "元の文へ戻る読み直しの診断 v3"  # v3（592 節の直し）: 元の行へ戻る側に、語の掛かりの全部（選ばない）を足す。v2（592 節）: 比べを 4 つに（控えだけ を分ける）。述語に付く語（名詞以外も）を出す。中身でない行の印。v1  # v1: 流す前の直し 2 つ。数の語に掛かり先の位置を出す。実行の欄は主な述語が在る時だけ埋まったと数える（「していない」も手掛かり）
ARMS = ("読みだけ", "控えだけ", "元の行へ戻る", "前後も読む")
SKIP_POS = ("PUNCT", "AUX", "ADP", "SCONJ", "CCONJ", "PART", "SYM")
NOTE_KEYS = ("控えの述語", "控えの名詞", "控えの言及")
BACK_KEYS = NOTE_KEYS + ("述語の間の掛かり", "数の語", "述語に付く語", "語の掛かりの全部")
DROP_ALL = ("PUNCT", "SYM")
UNMEASURED = "未測定"
KEEP = ("物", "先", "元", "実行", "主な述語")
PRED = ("VERB", "ADJ")
LINK = ("mark", "case")
SPAN = 1


def chapters(sentences):
    """文の並び → 章読みの本文の形（1 章 1 段落。文は切り直さない）。"""
    return [dict(章=1, 段落=[dict(番号=1, 文=list(sentences))])]


def row_of(position):
    return int(position.split(".")[-1])


def around(n, k, span=SPAN):
    """k 番目の行の前後各 span 文（1〜n の範囲）。前を先に。"""
    out = []
    for d in range(1, span + 1):
        out += [j for j in (k - d, k + d) if 1 <= j <= n]
    return out


def opened(n, k):
    """出発の行 k → 比べごとの開く行（原文を開き直すのは後ろの 2 つ。前の 2 つは受けた時の読みの欄と控えだけ）。"""
    return {ARMS[0]: [k], ARMS[1]: [k], ARMS[2]: [k], ARMS[3]: [k] + around(n, k)}


def arcs(toks):
    """解析の語の並び → (述語の間の掛かり, 数の語, 述語に付く語)。語 = (番号, 見出し語, 品詞, 掛かる先, 掛かり方, 表の形)。"""
    by = {t[0]: t for t in toks}
    links, nums, deps = [], [], []
    for t in toks:
        if t[2] in PRED and t[3] in by:
            words = [c[5] for c in toks if c[3] == t[0] and c[4] in LINK]
            links.append(dict(位置=t[0], 原形=t[1], 掛かり先の位置=t[3], 掛かり先=by[t[3]][1], 掛かり先の品詞=by[t[3]][2], 掛かり方=t[4], 繋ぎの語=words))
        if t[2] == "NUM":
            nums.append(dict(位置=t[0], 表の形=t[5], 掛かり先の位置=t[3], 掛かり先=by[t[3]][1] if t[3] in by else None, 掛かり方=t[4]))
        if t[3] in by and by[t[3]][2] in PRED and t[2] not in SKIP_POS:
            deps.append(dict(位置=t[0], 表の形=t[5], 品詞=t[2], 掛かり先の位置=t[3], 掛かり先=by[t[3]][1], 掛かり方=t[4]))
    return links, nums, deps


def all_arcs(toks):
    """解析の語の並び → 記号を除く全部の語の掛かり（選ばない。名詞で終わる文の主語と述べる語の組も残る）。"""
    return [dict(位置=t[0], 表の形=t[5], 品詞=t[2], 掛かり先の位置=t[3], 掛かり方=t[4]) for t in toks if t[2] not in DROP_ALL]


def filled(read):
    """読みの欄で埋まった数。実行は「していない」も手掛かりなので、主な述語が在る時だけ埋まったと数える（主な述語が無い時の初めの値と区別する）。"""
    n = sum(read[f] not in (None, "") for f in KEEP if f != "実行")
    return n + (1 if read["主な述語"] not in (None, "") else 0)


def reread(k, text, parse):
    """1 行を原文から読み直す。→ 読み・控え・掛かり・数の語と、数え。"""
    import i49_ledger_entry as LE
    import i49zzzzz_event_note as EN
    toks = parse(text)
    read = {f: LE.read(toks).get(f) for f in KEEP}
    note = EN.note(k, text, parse)
    links, nums, deps = arcs(toks)
    every = all_arcs(toks)
    return dict(行=k, 字の数=len(text), 読み=read, 控え=note, 述語の間の掛かり=links, 数の語=nums, 述語に付く語=deps, 語の掛かりの全部=every,
                数え=dict(読みの欄で埋まった数=filled(read), 控えの述語=len(note["述語"]),
                        控えの名詞=sum(len(v["名詞"]) for v in note["述語"]), 控えの言及=len(note["言及"]), 述語の間の掛かり=len(links), 数の語=len(nums), 述語に付く語=len(deps), 語の掛かりの全部=len(every)))


def tally(rows, per_row, keys=BACK_KEYS):
    """開いた行の集まり → 合計の数え。"""
    return {k: sum(per_row[r]["数え"][k] for r in rows) for k in keys}


def one(q, state, per_row, n, outside=()):
    import i49zzzzz_shiori_chapter as SC
    out = dict(問い=q["id"], 回答=UNMEASURED, 方式={})
    for m in SC.METHODS:
        rank = SC.ranked(state, q["q"], m)
        k = row_of(rank[0][0])
        op = opened(n, k)
        tied = sum(1 for _, v in rank if v == rank[0][1])
        out["方式"][m] = dict(出発の位置=rank[0][0], 出発の行=k, 出発の点=rank[0][1], 同じ点の行の数=tied, 順位表=[[row_of(p), v] for p, v in rank],
                             開く行=op, 反復=sum(len(v) - len(set(v)) for v in op.values()),
                             出発が中身でない行=k in outside, 読みだけの読み=per_row[k]["読み"], 読みの欄で埋まった数=per_row[k]["数え"]["読みの欄で埋まった数"],
                             控えだけの控え=per_row[k]["控え"], 控えだけの数え=tally(op[ARMS[1]], per_row, NOTE_KEYS),
                             読み直しの数え={a: tally(op[a], per_row) for a in ARMS[2:]})
    return out


def run(parse, article, questions):
    import i49zzzzz_shiori_chapter as SC
    sents, work = list(article["文"]), str(article["記事"])
    state = SC.new_state("\n".join(sents), work)
    SC.read_next(state, chapters(sents))
    n = len(sents)
    match = [e["位置"] == SC.pos(work, 1, 1, i + 1) and e["文"] == sents[i] for i, e in enumerate(state["索引"])]
    per_row = {k: reread(k, sents[k - 1], parse) for k in range(1, n + 1)}
    outside = tuple(article.get("中身でない行") or ())
    res = [one(q, state, per_row, n, outside) for q in questions]
    return dict(版=VERSION, 比べ=list(ARMS), 記事=article["記事"], 文の数=n, 位置の照合=dict(一致=sum(match), 全部=n, 索引の数=len(state["索引"])),
                行ごと=[per_row[k] for k in range(1, n + 1)], 問いごと=res, 出発ごとの開く行={k: opened(n, k) for k in range(1, n + 1)},
                中身でない行=list(outside),
                数え=dict(中身でない行が出発に成った問い=[[r["問い"], m] for r in res for m, v in r["方式"].items() if v["出発が中身でない行"]], 出発の行={r["問い"]: {m: v["出発の行"] for m, v in r["方式"].items()} for r in res},
                        方式で出発が違う問い=[r["問い"] for r in res if len({v["出発の行"] for v in r["方式"].values()}) > 1],
                        同じ点が並んだ出発=[[r["問い"], m] for r in res for m, v in r["方式"].items() if v["同じ点の行の数"] > 1],
                        開く行の数={r["問い"]: {m: {a: len(v["開く行"][a]) for a in ARMS} for m, v in r["方式"].items()} for r in res},
                        回答={r["問い"]: r["回答"] for r in res}, 反復=sum(v["反復"] for r in res for v in r["方式"].values()),
                        行ごとの数え={k: per_row[k]["数え"] for k in range(1, n + 1)}))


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
    o.write((json.dumps(dict(記事=res["記事"], 文の数=res["文の数"], 位置の照合=res["位置の照合"], 数え=res["数え"], 出発ごとの開く行=res["出発ごとの開く行"]), ensure_ascii=False, default=str) + "\n").encode("utf-8"))
    for r in res["問いごと"]:
        o.write((json.dumps(r, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
