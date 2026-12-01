"""I49zzzr: 問い掛けが指す状態を学んだ例から読み、候補の状態と照らして選ぶ。読み方は `intervention/i49zzzr_cue_state.py` の頭に書いた。

python tools/i49zzzr_cue_state_run.py --state_train <q12_state_train.tsv> <q13_state_train.tsv> --cue_train <q13_cue_train.tsv> --out <数.json> [--items <表.tsv> --aux <補助表.tsv>] [--cue_rows -2]
--neutral <q14> --neutral2 <q25 の雑談> --state_eval <q25 の言い換え> を付けると、言い方の違う 2 組を足す比べ（run136）だけを数える。
--add_train <状態の有る言い換えの学び用> --state_eval <評価用> を付けると（--neutral は付けない）、言い換えを学びに足す前と後を、同じ評価の文で比べる（run142）。
--neutral <q14_neutral_train.tsv> だけを付けると、状態を変えない文を「何も無い」と読めるか（run131）だけを数える（--cue_train は読まない物を渡して良い）。
--items を付けないと、比べ 1（題材を 1 つ抜く）だけ。付けると、比べ 2（その表の対を 2 つの条件で）も出す。出すのは数だけ。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzp_state_text as P  # noqa: E402
import i49zzzr_cue_state as R  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state_train", nargs="+", required=True)
    ap.add_argument("--cue_train")
    ap.add_argument("--items")
    ap.add_argument("--aux")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cue_rows", type=int, nargs="+", help="問い掛けと見る行（後ろからの番号。例: -2）。付けないと最後の 2 行")
    ap.add_argument("--explain", action="store_true", help="読み取りの中身（問い掛けの文、近い学びの文、近さを作る文字の組）も書き出す")
    ap.add_argument("--topic", action="store_true", help="題材の重なりで重みを付ける形（run113）も出す")
    ap.add_argument("--cue_add", help="足す問い掛けの例（run114）")
    ap.add_argument("--variants", help="評価の言い換えの表（run114）。--cue_add と一緒に使う")
    ap.add_argument("--neutral", help="状態を変えない文の表（run131。題材 / 対象 / 文 / 状態）。付けると、これだけを数えて出す")
    ap.add_argument("--neutral2", help="言い方の違う、状態を変えない文の表（run136。--neutral・--state_eval と一緒に使う）")
    ap.add_argument("--state_eval", help="学びに入れない、状態の有る言い換えの表（run136）")
    ap.add_argument("--add_train", help="足す学びの例（状態の有る言い換え。run142）。--state_eval と一緒に使う（--neutral は付けない）")
    a = ap.parse_args()
    if a.add_train:
        st, ad, ev = [x for p in a.state_train for x in P.read_train(p)], P.read_train(a.add_train), P.read_train(a.state_eval)
        tp = lambda rows: sorted({x[0] for x in rows})
        cnt = lambda rows: {y: sum(x[2] == y for x in rows) for y in sorted({x[2] for x in rows})}
        res = dict(学びの表=[os.path.basename(p) for p in a.state_train], 足す学びの表=os.path.basename(a.add_train), 評価の表=os.path.basename(a.state_eval),
                   元の例=len(st), 足す例=len(ad), 評価の文=len(ev), 状態ごとの数={"元の例": cnt(st), "足す例": cnt(ad), "評価の文": cnt(ev)},
                   題材が揃っているか=tp(ad) == tp(ev) and set(tp(ev)) <= set(tp(st)), 評価の文が学びに有る=sum(x[1] in {y[1] for y in st + ad} for x in ev),
                   **R.paraphrase_gain(st, ad, ev))
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    if a.neutral and a.neutral2:
        st, n1, n2, ev = [x for p in a.state_train for x in P.read_train(p)], P.read_train(a.neutral), P.read_train(a.neutral2), P.read_train(a.state_eval)
        tp = lambda rows: sorted({x[0] for x in rows})
        res = dict(学びの表=[os.path.basename(p) for p in a.state_train], 組={"相づち・道具の文": os.path.basename(a.neutral), "雑談": os.path.basename(a.neutral2)},
                   状態の有る言い換えの表=os.path.basename(a.state_eval), 元の例=len(st), 文の数={"相づち・道具の文": len(n1), "雑談": len(n2), "状態の有る言い換え": len(ev)},
                   題材が揃っているか=tp(n1) == tp(n2) == tp(ev) and set(tp(n1)) <= set(tp(st)), 題材の数=len(tp(n1)),
                   印が全部何も無いか=all(x[2] == R.NOTHING for x in n1 + n2), 状態の有る言い換えの正解=[x[2] for x in ev],
                   学びに無い印=sorted({x[2] for x in ev} - {x[2] for x in st}),
                   文の長さ={"相づち・道具の文": [len(x[1]) for x in n1], "雑談": [len(x[1]) for x in n2], "状態の有る言い換え": [len(x[1]) for x in ev]},
                   比べ=R.neutral_compare(st, {"相づち・道具の文": n1, "雑談": n2}, ev))
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    if a.neutral:
        st, ne = [x for p in a.state_train for x in P.read_train(p)], P.read_train(a.neutral)
        res = dict(学びの表=[os.path.basename(p) for p in a.state_train], 状態を変えない文の表=os.path.basename(a.neutral), 元の例=len(st), 状態を変えない文=len(ne),
                   文の長さ=[len(t) for _, t, _ in ne], 題材の数=len({x[0] for x in ne}), 元の例の何も無い=sum(y == R.NOTHING for _, _, y in st),
                   状態が残るか=R.neutral_keep(st, ne), 確かめの世界=R.neutral_keep(st, ne, mixed=True), 比べ役_印だけ付け替える=R.neutral_control(st, ne), 元の例への響き=R.neutral_cost(st, ne))
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps(res, ensure_ascii=False))
        return
    st = [x for p in a.state_train for x in P.read_train(p)]
    cu = R.read_cue_train(a.cue_train)
    res = dict(学びの表=[os.path.basename(p) for p in a.state_train] + [os.path.basename(a.cue_train)], 比べ1=R.loo_all(st, cu))
    if a.items:
        res["表"] = os.path.basename(a.items)
        res["問い掛けと見る行"] = a.cue_rows or "最後の 2 行"
        res["見方ごと_問い掛けの読み取り"] = R.cue_views(S.read_items(a.items), S.read_aux(a.aux), cu, tuple(a.cue_rows) if a.cue_rows else None)
        if a.explain:
            res["読み取りの中身"] = R.cue_explain(S.read_items(a.items), cu, tuple(a.cue_rows) if a.cue_rows else None)
        if a.topic:
            res["題材の重なりの重み"] = R.cue_topic(S.read_items(a.items), cu, tuple(a.cue_rows) if a.cue_rows else None)
        if a.variants:
            add = R.read_cue_train(a.cue_add) if a.cue_add else []
            trains = {"元の例": cu, **({"足した例だけ": add, "元と足した例": cu + add} if add else {})}
            va = R.read_variants(a.variants)
            res["言い換えの読み取り"] = R.variants_read(va, trains)
            if add:
                sets = R.repeat_sets(add)
                res["量と言い方を分ける"] = R.variants_read(va, {**sets, **{"元の例と " + k: cu + v for k, v in sets.items()}})
            res["言い換えの版ごとの対"] = R.variants_pairs(S.read_items(a.items), S.read_aux(a.aux), va, st, trains, tuple(a.cue_rows) if a.cue_rows else None)
        res["比べ2"] = R.measure(S.read_items(a.items), S.read_aux(a.aux), st, cu, tuple(a.cue_rows) if a.cue_rows else None)
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
