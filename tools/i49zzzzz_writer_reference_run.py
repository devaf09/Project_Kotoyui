"""I49zzzzz 段 2（run149）: 別の書き手の会話で、対象の受け渡しを見る。読み方は `intervention/i49zzzzz_writer_reference.py` の頭に書いた。

3 つの使い方:
  形を見る:  python tools/i49zzzzz_writer_reference_run.py --writers <会話の表 …> --cards <場面の表> --check
             群の数・ラベルの種類・発話の数だけを出す（採点しない）。
  語に切る:  … --parse <出す conllu>   履歴を丸ごと（履|ID）と、発話ごとの中身（発|ID|k）を GiNZA で解析する。conllu は材料と同じ扱い。
  形の写し:  数える時の引数に --dump を足す。発話ごとの形（話し手の番号・「？」の有無・出た候補・学びの語と合った数）だけを出す（開発用）。
  語板で数える: 数える時の引数に --content <content_boards.json> を足す。語板の属性の近さで対象を選ぶ読み方と、手触りの診断だけを出す（開発用）。
  外の文で数える: 数える時の引数に --corpus <外の文の conllu …> を足す。作業の名前の名詞と返事の述語の、係り受けの数えで対象を選ぶ読み方だけを出す（開発用。`intervention/i49zzzzz_outside_link.py`）。
  対で数える:   数える時の引数に --pairs --content <語板> --corpus <外の文の conllu …> を足す。場面の表は #93 の形に 対（場面の番号）と 版（A / B / 両方）の列を足した物（run151）。
  数える:    … --train <run147 の学びの表> --train_gold <run147 の正解の対応の表> --train_conllu <run147 の conllu> --conllu <上の conllu> --out <数.json>
表: 会話 = ID / 履歴 / 照会対象。場面 = #85 の形（カード / 場面 / 作業A / 作業B / 最終返答の対象 / 最終返答が伝える状態 / 最後に名が出る作業 / 間に入る発話）か、
     #93 の形（カード / 場面 / 古い問いの対象 / もう一つの作業 / 間の発話 / 最終返答の対象 / 最終返答の状態 / 人数 / 問いの表記）。ID = カード。
予測に使うのは、履歴と、候補（作業A・作業B の名前）と、状態を読む試験では照会対象だけ。場面のその他の列は採点と群分けにだけ使う。出すのは数だけ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_task_reference as R  # noqa: E402
import i49zzzzz_writer_reference as W  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402


PAIR_BASE = ("直近名", "直前の対象・新しい方", W.BOARD, W.BOARD_HOLD, "手触り・名前と近くの語", "板と手触り")


def resolve(v, card):
    """「A」「作業A」や名前そのものを、作業の名前に直す。どちらでもなければ None。"""
    v = (v or "").strip()
    a, b = card["作業A"], card["作業B"]
    if v in (a, "A", "作業A", "Ａ"):
        return a
    if v in (b, "B", "作業B", "Ｂ"):
        return b
    return None


def card_view(c):
    """場面の表の 2 つの形（#85 の形、#93 の形）を、同じ形に直す。→ dict(候補, 対象 か None, 状態, 群)。"""
    if "古い問いの対象" in c:                                         # #93 の形: 古い問いの対象 / もう一つの作業 / 間の発話 / 最終返答の対象 / 最終返答の状態
        old, other = c["古い問いの対象"], c["もう一つの作業"]
        v = c["最終返答の対象"].strip()
        tgt = old if v in (old, "古い問いの対象") else (other if v in (other, "もう一つの作業") else None)
        group = "不明" if tgt is None else f"{c['間の発話']}→{'古い問い' if tgt == old else '新しい問い'}"
        if c.get("版"):                                               # 対の形（run151）: 対 = 場面の番号、版 = A / B / 両方。群は版で分ける
            group = "不明" if tgt is None else f"{c['版']} 版"
        return dict(候補=[old, other], 対象=tgt, 状態=c["最終返答の状態"], 群=group, 対=c.get("対"), 版=c.get("版"))
    tgt, last = resolve(c["最終返答の対象"], c), resolve(c["最後に名が出る作業"], c)
    mid = "割り込み" if "割り込み" in c["間に入る発話"] else ("相づち" if "相づち" in c["間に入る発話"] else c["間に入る発話"])
    return dict(候補=[c["作業A"], c["作業B"]], 対象=tgt, 状態=c["最終返答が伝える状態"], 群="不明" if tgt is None else f"{mid}・{'一致' if last == tgt else '不一致'}")


def load(writers, cards):
    cs = {c["カード"]: c for c in cards}
    out, seen = [], {}
    for path in writers:
        for r in read_tsv(path):
            v = card_view(cs[r["ID"]])
            if v.get("対"):                                                    # 対の形: 同じ対の 3 つの版は同じ並びにする（違いを最後の一言だけにする）
                flip = seen.setdefault(v["対"], len(seen)) % 2 == 1
            else:
                flip = len(out) % 2 == 1
            cands = v["候補"][::-1] if flip else v["候補"]                      # 候補の並びは、行ごと（対ごと）に入れ替える（並びに意味を持たせない）
            out.append(dict(ID=r["ID"], 履歴=r["履歴"], 照会対象=r["照会対象"], 候補=cands, 群=v["群"], 対=v.get("対"), 版=v.get("版"),
                            正解対象=v["対象"] if v["対象"] else R.UNDECIDABLE, 正解状態=v["状態"] if v["対象"] else R.UNDECIDABLE,
                            発話=[(a, b, []) for a, b in W.utterances(r["履歴"])]))
    assert len({r["ID"] for r in out}) == len(out), "会話の ID が重なっている"
    return out


def check(rows, cards):
    return dict(会話=len(rows), 場面=len(cards), 群=dict(sorted(Counter(r["群"] for r in rows).items())),
                正解状態=dict(sorted(Counter(r["正解状態"] for r in rows).items())), 発話の数=dict(sorted(Counter(len(r["発話"]) for r in rows).items())),
                印の無い発話=sum(a == "" for r in rows for a, _, _ in r["発話"]), 話し手の数=dict(sorted(Counter(len({a for a, _, _ in r["発話"]}) for r in rows).items())),
                印が二字以上の会話=sum(any(len(a) > 1 for a, _, _ in r["発話"]) for r in rows),
                最後の発話が尋ねる側=sum(r["発話"][-1][0] == r["発話"][0][0] for r in rows),
                最後の発話に候補の名前=sum(any(c in r["発話"][-1][1] for c in r["候補"]) for r in rows),
                候補が履歴に出ない=sum(any(c not in r["履歴"] for c in r["候補"]) for r in rows),
                照会対象が決まりと合う=sum(r["照会対象"] == (r["正解対象"] if r["正解対象"] != R.UNDECIDABLE else card_view({c["カード"]: c for c in cards}[r["ID"]])["候補"][0]) for r in rows),
                疑問符の有る会話=sum(("？" in r["履歴"] or "?" in r["履歴"]) for r in rows))


def dump(rows, tab):
    """原因を見るための形だけの写し（開発用。文・語・名前は出さない）。発話ごとに:
    話 = 話し手の番号（出た順）、問 = 「？」「?」が有るか、名 = 出た候補（A/B、出た順）、手 = 学びの語と合った数、読 = その発話を Table で読んだ印（頭 1 字）、
    呼 = 中身に他の話し手の印が出るか（その番号）、字 = 字数、
    節 = 句点・疑問符・感嘆符で切った区間ごとの、出た候補と、区間の終わりが「？」か（「A？」「。」「BA。」の形）。"""
    out = []
    for r in rows:
        who = []
        for a, _, _ in r["発話"]:
            if a not in who:
                who.append(a)
        us = []
        for a, text, toks in r["発話"]:
            names = sorted(((text.find(c), "AB"[i]) for i, c in enumerate(r["候補"]) if c in text))
            st, n = tab.read(T.feats(toks))
            segs = [g for g in W.segments(text)]
            節 = ["".join(x for _, x in sorted((g.find(c), "AB"[i]) for i, c in enumerate(r["候補"]) if c in g)) + ("？" if g[-1:] in "？?" else "。") for g in segs]
            us.append(dict(話=who.index(a), 問=("？" in text or "?" in text), 名="".join(x for _, x in names), 節=節, 手=n, 読=st[0],
                           呼=[who.index(w) for w in who if w != a and len(w) > 1 and w in text], 字=len(text)))
        gold = "不" if r["正解対象"] == R.UNDECIDABLE else "AB"[r["候補"].index(r["正解対象"])]
        out.append(dict(ID=r["ID"], 群=r["群"], 対象=gold, 状態=r["正解状態"][0], 発話=us))
    return out


def parse(rows, path):
    import spacy
    nlp = spacy.load("ja_ginza")
    ids, texts = [], []
    for r in rows:
        ids.append(f"履|{r['ID']}")
        texts.append(r["履歴"])
        for k, (_, b, _) in enumerate(r["発話"], 1):
            ids.append(f"発|{r['ID']}|{k}")
            texts.append(b)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {s}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writers", nargs="+", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--train")
    ap.add_argument("--train_gold")
    ap.add_argument("--train_conllu")
    ap.add_argument("--parse")
    ap.add_argument("--conllu")
    ap.add_argument("--out")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--content", help="語板（content_boards.json）。渡すと、語板の属性を使う読み方（開発用）だけを数える")
    ap.add_argument("--corpus", nargs="+", help="外の文の conllu（語に切って掛かり方を付けた物）。渡すと、名詞と述語の係り受けの数えを使う読み方（開発用）だけを数える")
    ap.add_argument("--pairs", action="store_true", help="対の検証（run151）。--content と --corpus も渡す。先に決めた読み方を全部当てて、対ごとの数を出す")
    a = ap.parse_args()
    cards = read_tsv(a.cards)
    ev = load(a.writers, cards)
    if a.check:
        print(json.dumps(check(ev, cards), ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    if a.parse:
        print(json.dumps({"語に切った文": parse(ev, a.parse)}, ensure_ascii=False))
        return
    tg = {g["ID"]: g for g in read_tsv(a.train_gold)}
    tsents = T.read_conllu(a.train_conllu)
    train, missing = [], 0
    for r in read_tsv(a.train):
        sid = f"表|{r['ID']}"
        missing += sid not in tsents
        train.append(dict(状態=tg[r["ID"]]["状態"], 言い方の語=tsents.get(sid, [])))
    sents = T.read_conllu(a.conllu)
    for r in ev:
        missing += f"履|{r['ID']}" not in sents
        r["履歴の語"] = sents.get(f"履|{r['ID']}", [])
        us = []
        for k, (who, text, _) in enumerate(r["発話"], 1):
            sid = f"発|{r['ID']}|{k}"
            missing += sid not in sents
            us.append((who, text, sents.get(sid, [])))
        r["発話"] = us
    if a.pairs:
        import i49m_attr_base as AB
        import i49zzzm_stay as M
        import i49zzzv_word_gate as G
        import i49zzzzz_outside_link as L
        attr = AB.AttrBase(json.load(open(a.content, encoding="utf-8")))
        lines = {i: [(t[1], t[2]) for _, _, toks in r["発話"] for t in toks if t[2] in W.CONTENT] for i, r in enumerate(ev)}
        voc, swp = G.Vocab(lines, attr), G.Vocab(lines, attr, swap=True)
        cnt = L.count((toks for p in a.corpus for _, _, toks in M.read_sents(p)), {v for r in ev for v in L.parts(r)[1]})
        got = {m: {r["ID"]: W.pick_target(r, m)[0] for r in ev} for m in PAIR_BASE}
        for r in ev:
            for m, x in W.attr_targets(r, voc, swp).items():
                got.setdefault(m, {})[r["ID"]] = x
        lk, diag, nouns, _, _ = L.targets(ev, cnt)
        got.update({m: x for m, x in lk.items() if "生の件数 1 以上" in m})
        j = diag[L.name_of(1)]
        res = dict(conllu_に無い文=missing, 会話の表=[os.path.basename(p) for p in a.writers], 外の文の表=[os.path.basename(p) for p in a.corpus], 会話=len(ev),
                   群=dict(sorted(Counter(r["群"] for r in ev).items())), 対ごと=L.pair_score(ev, got),
                   係り受けの種類={v: dict(sorted(Counter(j[r["ID"]]["種類"] for r in ev if r["版"] == v).items())) for v in ("A", "B", "両方")},
                   手触りの種類={v: dict(sorted(Counter(W.touch_kind(r) for r in ev if r["版"] == v).items())) for v in ("A", "B", "両方")},
                   候補の名詞=len(nouns), 外の文に出る候補の名詞=sum(cnt["名"].get(w, 0) > 0 for w in nouns),
                   行ごと=[dict(ID=r["ID"], 対=r["対"], 版=r["版"], 答え={m: ("保留" if got[m][r["ID"]] in R.HOLDS else ("当たり" if got[m][r["ID"]] == r["正解対象"] else "誤対象")) for m in got}) for r in ev])
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(json.dumps({k: v for k, v in res.items() if k != "行ごと"}, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    if a.corpus:
        import i49zzzm_stay as M
        import i49zzzzz_outside_link as L
        preds = {v for r in ev for v in L.parts(r)[1]}
        cnt = L.count((toks for p in a.corpus for _, _, toks in M.read_sents(p)), preds)
        res = dict(会話の表=[os.path.basename(p) for p in a.writers], 外の文の表=[os.path.basename(p) for p in a.corpus], **L.measure(ev, cnt))
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    if a.content:
        import i49m_attr_base as AB
        import i49zzzv_word_gate as G
        attr = AB.AttrBase(json.load(open(a.content, encoding="utf-8")))
        lines = {i: [(t[1], t[2]) for _, _, toks in r["発話"] for t in toks if t[2] in W.CONTENT] for i, r in enumerate(ev)}
        res = dict(会話の表=[os.path.basename(p) for p in a.writers], 語板の見出しの数=len(attr.by), **W.measure_attr(ev, G.Vocab(lines, attr), G.Vocab(lines, attr, swap=True)))
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    if a.dump:
        tab = T.Table([(T.feats(t["言い方の語"]), t["状態"]) for t in train])
        print(json.dumps(dump(ev, tab), ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        return
    res = dict(conllu_に無い文=missing, 学びの表=os.path.basename(a.train), 会話の表=[os.path.basename(p) for p in a.writers], 場面の表=os.path.basename(a.cards),
               群=dict(sorted(Counter(r["群"] for r in ev).items())), **W.measure(train, ev))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    slim = {k: v for k, v in res.items() if k != "行ごと"}
    print(json.dumps(slim, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
