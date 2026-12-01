"""I49zzzv: 意味の入口を語板の属性で確かめる道具（語だけ）。読み方は `intervention/i49zzzv_word_gate.py` の頭に書いた。

2 つの使い方:
  語に切る:  python tools/i49zzzv_word_gate_run.py --lines <行の表.tsv> --q17 <問いの表.tsv> --parse <出す conllu>
             棚の行と問いの文を GiNZA（ja_ginza）で解析して conllu にする。sent_id は「行|作品ID|行の番号」「問|問ID」。
  数える:    python tools/i49zzzv_word_gate_run.py --lines <行の表.tsv> --q17 <問いの表.tsv> --conllu <上の conllu> --content <content_boards.json> --out <数.json> [--examples <例.json>] [--k 10] [--picks 6]
  行で引く:  上の「数える」に --lines_run を足す。行の検索に入れた時の、正解の行の順位（文字 2 つ組の珍しさの数え / 属性 4 通り / 属性を入れ替えた比べ / 文字と属性を順位の平均で合わせた物）。
  対で数える: python tools/i49zzzv_word_gate_run.py --lines <行> --q17 <問い> --pairs <言い換えの対.tsv（問ID / 問いの語 / 本文の語）> --parse <出す conllu>   （対の両側を語に切る。sent_id は「対|問ID|問」「対|問ID|本」）
             python tools/i49zzzv_word_gate_run.py --lines <行> --q17 <問い> --conllu <棚と問いの conllu> --content <content_boards.json> --pairs <対.tsv> --pairs_conllu <上の conllu> --out <数.json>
             人が付けた対で、相方が棚の語の中で何番目に来るか（出す数は、問ID・分け・順位だけ。語は入れない）。
出す数（--out）には、語そのものを入れない（数と問いの ID だけ）。黄金比の歩みで選んだ例（語が入る）は --examples の別のファイルに出す（リポジトリには入れない）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49m_attr_base as AB  # noqa: E402
import i49zzzl_word_scene as L  # noqa: E402
import i49zzzv_word_gate as G  # noqa: E402
from i49zzzt_q17_run import read_table  # noqa: E402
from i49zzzt_tree_run import golden, read_lines  # noqa: E402


def sentences(rows, table):
    for b, _, k, ln in rows:
        yield f"行|{b}|{k}", ln
    for r in table:
        yield f"問|{r['問ID']}", r["問い"]


def parse(rows, table, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = zip(*sentences(rows, table))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for sid, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {sid}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def load(rows, table, toks):
    """→ (lines = {行の位置: 語の並び}, queries = [dict(id, row, toks)])。"""
    pos = {(b, k): i for i, (b, _, k, _) in enumerate(rows)}
    lines = {i: toks.get(f"行|{b}|{k}", []) for (b, k), i in pos.items()}
    queries = [dict(id=r["問ID"], row=pos[(r["作品ID"], int(r["正解行"]))], toks=toks.get(f"問|{r['問ID']}", [])) for r in table]
    return lines, queries


def run(lines, queries, attr, k=10, picks=6):
    voc, swp = G.Vocab(lines, attr), G.Vocab(lines, attr, swap=True)
    n = len(queries)
    shifts = [s for s in (1, n // 3, n // 2) if 0 < s < n]
    out = dict(行の合計=len(lines), 問いの数=n, 語板の属性の数=attr.n_attr, 語板の見出しの数=len(attr.by), 棚の語=G.coverage(lines, attr),
               問いの語=G.coverage({i: q["toks"] for i, q in enumerate(queries)}, attr),
               語だけで引く=dict(そのまま=G.reach(queries, lines, voc, 0, k), 属性を入れ替えた=G.reach(queries, lines, swp, 0, k),
                           正解をずらした=[G.reach(queries, lines, voc, s, k) for s in shifts]))
    recs = G.reach(queries, lines, voc, 0, k, detail=True)
    out["問いごと"] = [dict(問ID=q["id"], 分け=[r["cls"] for r in recs if r["id"] == q["id"]], 順位=[r["rank"] for r in recs if r["id"] == q["id"]]) for q in queries]
    ex = [dict(問ID=r["id"], 問いの語="/".join(r["word"]), 分け=r["cls"], 順位=r["rank"], 相方="/".join(r["partner"]) if r["partner"] else None) for r in (recs[i] for i in golden(len(recs), picks))]
    return out, ex


def run_lines(rows, lines, queries, table, attr, picks=6, abstain=False):
    """行の検索に入れる。→ 検索ごとの数、問いごとの順位と上位 3 行の番号（語は入れない）。"""
    import numpy as np
    import i49zzzt_books as B
    from i49zzzt_q17_run import overlap, rank_of
    idf = B.FlatIdf(rows)
    la, sw = G.LineAttr(lines, G.Vocab(lines, attr)), G.LineAttr(lines, G.Vocab(lines, attr, swap=True))
    text = {r["問ID"]: r["問い"] for r in table}
    ov = [overlap(text[q["id"]], rows[q["row"]][3]) for q in queries]
    med = float(np.median(ov))
    methods = [("文字 2 つ組の数え（珍しさの重み）", lambda q: idf.scores([text[q["id"]]]))]
    for how in G.HOWS:
        for wt in G.WEIGHTS:
            if how == "同じ見出し語だけ":
                methods.append((f"見出し語・{wt}", (lambda wt: lambda q: la.scores(q["toks"], "同じ見出し語だけ", wt))(wt)))
                methods.append((f"文字 + 見出し語・{wt}", (lambda wt: lambda q: G.fuse(idf.scores([text[q["id"]]]), la.scores(q["toks"], "同じ見出し語だけ", wt)))(wt)))
                continue
            methods.append((f"属性・{how}・{wt}", (lambda how, wt: lambda q: la.scores(q["toks"], how, wt))(how, wt)))
            methods.append((f"属性を入れ替えた・{how}・{wt}", (lambda how, wt: lambda q: sw.scores(q["toks"], how, wt))(how, wt)))
            methods.append((f"文字 + 属性・{how}・{wt}", (lambda how, wt: lambda q: G.fuse(idf.scores([text[q["id"]]]), la.scores(q["toks"], how, wt)))(how, wt)))
            methods.append((f"文字 + 属性を入れ替えた・{how}・{wt}", (lambda how, wt: lambda q: G.fuse(idf.scores([text[q["id"]]]), sw.scores(q["toks"], how, wt)))(how, wt)))
    if abstain:                                                 # run141: 先に決めた合わせ方 1 つ（手掛かりの無い側は数えない）。珍しさの重みだけ
        ch = lambda q: idf.scores([text[q["id"]]])
        methods.append(("文字 + 見出し語・珍しさ・無い側は数えない", lambda q: G.fuse_abstain(ch(q), la.scores(q["toks"], "同じ見出し語だけ", "珍しさ"))))
        methods.append(("文字 + 属性・全部の語・珍しさ・無い側は数えない", lambda q: G.fuse_abstain(ch(q), la.scores(q["toks"], "全部の語", "珍しさ"))))
        methods.append(("文字 + 属性を入れ替えた・全部の語・珍しさ・無い側は数えない", lambda q: G.fuse_abstain(ch(q), sw.scores(q["toks"], "全部の語", "珍しさ"))))

    def summ(rs):
        return dict(問い=len(rs), 一位=sum(r == 1 for r in rs), 十位以内=sum(r <= 10 for r in rs), 百位以内=sum(r <= 100 for r in rs),
                    順位の逆数の平均=round(float(np.mean([1.0 / r for r in rs])), 4) if rs else None, 順位の真ん中=float(np.median(rs)) if rs else None)

    out = dict(行の合計=len(rows), 問いの数=len(queries), 重なりの真ん中=round(med, 4), 検索=[], 問いごと=[dict(問ID=q["id"], 重なり=round(o, 3), 順位={}, 上位={}) for q, o in zip(queries, ov)])
    for name, fn in methods:
        ranks = []
        for q, rec in zip(queries, out["問いごと"]):
            sc = fn(q)
            ranks.append(rank_of(sc, q["row"]))
            rec["順位"][name] = ranks[-1]
            if "入れ替えた" not in name:
                rec["上位"][name] = [f"{rows[i][0]}:{rows[i][2]}" for i in np.argsort(-sc, kind="stable")[:3].tolist()]
        out["検索"].append(dict(検索=name, 全体=summ(ranks), 重なりが少ない側=summ([r for r, o in zip(ranks, ov) if o <= med]), 重なりが多い側=summ([r for r, o in zip(ranks, ov) if o > med])))
    if abstain:                                                 # 決まりが何問・何行で働いたか（問いと棚だけで数えられる物）
        for q, rec in zip(queries, out["問いごと"]):
            c, a_ = idf.scores([text[q["id"]]]), la.scores(q["toks"], "全部の語", "珍しさ")
            rec["手掛かり"] = dict(文字の点が_0_の行=int(np.sum(c == 0)), 属性の点が_0_の行=int(np.sum(a_ == 0)), どちらも_0_の行=int(np.sum((c == 0) & (a_ == 0))),
                                 文字の点が全部同じ=bool(np.all(c == c[0])), 属性の点が全部同じ=bool(np.all(a_ == a_[0])), 正解の行の文字の点が_0=bool(c[q["row"]] == 0), 正解の行の属性の点が_0=bool(a_[q["row"]] == 0))
        hs = [r["手掛かり"] for r in out["問いごと"]]
        out["決まりの働き"] = dict(文字の点が全部同じ問い=sum(h["文字の点が全部同じ"] for h in hs), 属性の点が全部同じ問い=sum(h["属性の点が全部同じ"] for h in hs),
                                文字の点が_0_の行の平均=round(float(np.mean([h["文字の点が_0_の行"] for h in hs])), 1), 属性の点が_0_の行の平均=round(float(np.mean([h["属性の点が_0_の行"] for h in hs])), 1),
                                どちらも_0_の行の平均=round(float(np.mean([h["どちらも_0_の行"] for h in hs])), 1), 正解の行の文字の点が_0_の問い=sum(h["正解の行の文字の点が_0"] for h in hs), 正解の行の属性の点が_0_の問い=sum(h["正解の行の属性の点が_0"] for h in hs))
    out["例"] = [dict(問ID=out["問いごと"][i]["問ID"], 重なり=out["問いごと"][i]["重なり"], 順位=out["問いごと"][i]["順位"]) for i in golden(len(queries), picks)]
    return out


def run_pairs(lines, table, toks, attr, k=10):
    voc, swp = G.Vocab(lines, attr), G.Vocab(lines, attr, swap=True)
    pairs = [dict(id=r["問ID"], q=toks.get(f"対|{r['問ID']}|問", []), t=toks.get(f"対|{r['問ID']}|本", [])) for r in table]
    n = len(pairs)
    shifts = [s for s in (1, n // 3, n // 2) if 0 < s < n]
    recs = G.pair_reach(pairs, voc, 0, k, detail=True)
    return dict(対の数=n, そのまま=G.pair_reach(pairs, voc, 0, k), 属性を入れ替えた=G.pair_reach(pairs, swp, 0, k), 相方をずらした=[G.pair_reach(pairs, voc, s, k) for s in shifts],
                対ごと=[dict(問ID=r["id"], 分け=r["cls"], 順位=r["rank"]) for r in recs])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--q17", required=True)
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--out")
    ap.add_argument("--examples")
    ap.add_argument("--lines_run", action="store_true")
    ap.add_argument("--abstain", action="store_true", help="run141: 合わせ方「手掛かりの無い側は数えない」の 3 本を足し、決まりが働いた数も出す（--lines_run と一緒に使う）")
    ap.add_argument("--pairs")
    ap.add_argument("--pairs_conllu")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--picks", type=int, default=6)
    a = ap.parse_args()
    rows, table = read_lines(a.lines), read_table(a.q17)
    if a.parse and a.pairs:
        import spacy
        nlp = spacy.load("ja_ginza")
        sents = [(f"対|{r['問ID']}|{side}", r[col]) for r in read_table(a.pairs) for side, col in (("問", "問いの語"), ("本", "本文の語"))]
        with open(a.parse, "w", encoding="utf-8", newline="\n") as f:
            for (sid, _), doc in zip(sents, nlp.pipe([t for _, t in sents])):
                f.write(f"# sent_id = {sid}\n")
                for i, t in enumerate(doc, 1):
                    head = 0 if t.head.i == t.i else t.head.i + 1
                    f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
                f.write("\n")
        print(json.dumps(dict(解析した文=len(sents)), ensure_ascii=False))
        return
    if a.parse:
        print(json.dumps(dict(解析した文=parse(rows, table, a.parse)), ensure_ascii=False))
        return
    lines, queries = load(rows, table, L.read_conllu(a.conllu))
    attr = AB.AttrBase(json.load(open(a.content, encoding="utf-8")))
    if a.pairs:
        out = run_pairs(lines, read_table(a.pairs), L.read_conllu(a.pairs_conllu), attr, a.k)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print(json.dumps(out, ensure_ascii=False))
        return
    if a.lines_run:
        out = run_lines(rows, lines, queries, table, attr, a.picks, a.abstain)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print(json.dumps(out["検索"], ensure_ascii=False))
        return
    out, ex = run(lines, queries, attr, a.k, a.picks)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    if a.examples:
        with open(a.examples, "w", encoding="utf-8", newline="\n") as f:
            json.dump(ex, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "問いごと"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
