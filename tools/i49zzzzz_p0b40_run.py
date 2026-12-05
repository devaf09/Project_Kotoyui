"""I49zzzzz P0-B の続き（掲示板 #393）: 185 節の初期選択を既存の振り返りに渡す小さな対照。作りは `intervention/i49zzzzz_p0b40.py` の頭に書いた。

python tools/i49zzzzz_p0b40_run.py --writers <会話の表 …> --cards <場面の表> --log <日誌の表> --log_conllu <日誌の conllu> --pick ID
    --answers 文 … --golds 作業名 … --initial <185 節の出力 json> --initial-index 番号 … --new-line 文 [--out <数.json>] [--talk-out <文入り.json>]
初期選択は --initial の各番号の「波・日誌ごと」の答え（名札）と差。C の話者は、主 = 返事と同じ話し手、変種 = 別の話し手（測る前に固定）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i49zzzz_target_verb as T  # noqa: E402
import i49zzzzz_demo_log as D  # noqa: E402
import i49zzzzz_demo_log_run as DL  # noqa: E402
import i49zzzzz_p0b37_run as G  # noqa: E402
import i49zzzzz_p0b40 as Q  # noqa: E402
import i49zzzzz_writer_reference_run as RUN  # noqa: E402
from i49zzzz_target_verb_run import read_tsv  # noqa: E402

OTHER = "別の話し手"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writers", nargs="+", required=True)
    ap.add_argument("--cards", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--log_conllu", required=True)
    ap.add_argument("--pick", required=True)
    ap.add_argument("--answers", nargs="+", required=True)
    ap.add_argument("--golds", nargs="+", required=True)
    ap.add_argument("--initial", required=True)
    ap.add_argument("--initial-index", nargs="+", type=int, required=True)
    ap.add_argument("--new-line", required=True)
    ap.add_argument("--out")
    ap.add_argument("--talk-out")
    a = ap.parse_args()
    assert len(a.answers) == len(a.golds) == len(a.initial_index)
    rows = RUN.load(a.writers, read_tsv(a.cards))
    row = next(x for x in rows if x["ID"] == a.pick)
    cands = list(row["候補"])
    assert all(g in cands for g in a.golds)
    logs = read_tsv(a.log)
    _, auto, _ = DL.entries(logs, T.read_conllu(a.log_conllu))
    mem = D.memory(auto)
    init = {x["番号"]: x["波・日誌ごと"] for x in json.load(open(a.initial, encoding="utf-8"))["答え"]}
    untag = {f"作業{i + 1}": c for i, c in enumerate(cands)}
    import spacy
    nlp = spacy.load("ja_ginza")
    texts = a.answers + [a.new_line]
    parsed = [G.to_toks(d) for d in nlp.pipe(texts)]
    new_line = (a.new_line, parsed[-1])
    lab, raw = [], []
    for k, (text, gold, idx) in enumerate(zip(a.answers, a.golds, a.initial_index)):
        ini = (untag[init[idx]["答え"]], init[idx]["差"])
        conds = [(Q.LATER[0], None), (Q.LATER[1], None), (Q.LATER[2], row["発話"][-1][0]), (Q.LATER[2] + "（変種: 別の話し手）", OTHER)]
        for kind, spk in conds:
            x = Q.case(row, logs, mem, (text, parsed[k]), ini, kind.split("（")[0], new_line, spk)
            x["後報"] = kind
            raw.append(dict(文=k + 1, 返事=text, 正解=gold, **x))
            lab.append(dict(文=k + 1, 正解={c: f"作業{i + 1}" for i, c in enumerate(cands)}[gold], **Q.label(x, cands, gold)))
    s = json.dumps(dict(ID=a.pick, 条件=lab), ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(s)
    if a.talk_out:
        open(a.talk_out, "w", encoding="utf-8").write(json.dumps(dict(ID=a.pick, 候補=cands, 新しい一言=a.new_line, 条件=raw), ensure_ascii=False, indent=1, default=list))
    print(s)


if __name__ == "__main__":
    main()
