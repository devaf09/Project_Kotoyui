"""I49zzzp: 文から状態を読んで、状態の表に入れる。読み方は `intervention/i49zzzp_state_text.py` の頭に書いた。

python tools/i49zzzp_state_text_run.py --items <scene_items_v3.tsv> --aux <scene_items_v3_aux.tsv> --out <数.json> [--conllu <語に切った conllu>] [--train <学び用の例.tsv>]
--conllu を付けると、文の見方ごと（文字 2 つ組、語の全部、働きの語だけ、内容語だけ）の数を出す。
conllu は `python tools/i49zzzl_word_scene_run.py --items <表.tsv> --parse <出す conllu>` で作る（sent_id は「問|役|行」）。
出すのは数だけ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzp_state_text as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--aux", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--conllu")
    ap.add_argument("--train", help="別の題材の学び用の例（題材 / 対象 / 文 / 状態）。付けると、その例で学んで表の状態の有る行を当てる数だけ出す")
    a = ap.parse_args()
    qs, aux = S.read_items(a.items), S.read_aux(a.aux)
    if a.train:
        res = dict(表=os.path.basename(a.items), 学びの表=os.path.basename(a.train), **P.transfer(P.read_train(a.train), qs, aux))
    elif a.conllu:
        sents = P.read_conllu(a.conllu)
        need = [f"{q['問']}|履歴|{i}" for q in qs for i in range(1, len(q["履歴"]) + 1)]
        res = dict(表=os.path.basename(a.items), 履歴の行=len(need), conlluに無い行=sum(k not in sents for k in need),
                   語の数=dict(全部=sum(len(sents.get(k, [])) for k in need), 内容語=sum(u in P.CONTENT for k in need for _, u in sents.get(k, []))),
                   見方ごと={v: P.measure(qs, aux, P.view(v, sents)) for v in P.VIEWS})
    else:
        res = dict(表=os.path.basename(a.items), **P.measure(qs, aux))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
