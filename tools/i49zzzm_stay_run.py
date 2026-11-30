"""I49zzzm: 名詞の使われ方から「後にも残るか」を数えから学び、場面の 2 択の鍵の重みに使う。読み方は `intervention/i49zzzm_stay.py` の頭に書いた。

学ぶ:   python tools/i49zzzm_stay_run.py --corpus <物語の conllu> --counts <数え.json> [--k 3] [--shift 0] [--max_sents 0]
        --shift を付けると確かめ用の数え（遠い文を見る。重みはほぼ平らになるはず）。
数える: python tools/i49zzzm_stay_run.py --items <表.tsv> --conllu <表の conllu> --counts <数え.json> --out <数.json> [--powers 0,1,2,4] [--half 0.5]
        表の conllu は tools/i49zzzl_word_scene_run.py --parse で作った物（sent_id は「問|役|行」）。
出すのは数だけ。学ぶ時は、よく出る使われ方（200 回以上）の、残りやすい方と残りにくい方の 20 個ずつも出す。
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402
import i49zzzk_text_scene as K  # noqa: E402
import i49zzzm_stay as M  # noqa: E402


def save_counts(path, cnt, meta):
    json.dump(dict(meta=meta, counts=[[list(k), n, s] for k, (n, s) in cnt.items()]), open(path, "w", encoding="utf-8"), ensure_ascii=False)


def load_counts(path):
    d = json.load(open(path, encoding="utf-8"))
    return {tuple(k): (n, s) for k, n, s in d["counts"]}, d["meta"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus")
    ap.add_argument("--counts", required=True)
    ap.add_argument("--k", type=int, default=M.K_NEXT)
    ap.add_argument("--shift", type=int, default=0)
    ap.add_argument("--max_sents", type=int, default=0)
    ap.add_argument("--items")
    ap.add_argument("--conllu")
    ap.add_argument("--out")
    ap.add_argument("--powers", default="0,1,2,4")
    ap.add_argument("--half", type=float, default=M.HALF)
    a = ap.parse_args()
    if a.corpus:
        t0 = time.time()
        sents = M.read_sents(a.corpus)
        if a.max_sents:
            sents = itertools.islice(sents, a.max_sents)
        cnt = M.learn(sents, a.k, a.shift)
        n, s = cnt.get(M.ALL, (0, 0))
        meta = dict(K=a.k, shift=a.shift, 名詞の数=n, 残った数=s, 全部の割合=round(s / n, 5) if n else None, 鍵の数=len(cnt), 秒=round(time.time() - t0))
        big = sorted(((M.rate(cnt, k[1], k[2]) , k[1], k[2], v[0]) for k, v in cnt.items() if k[0] == "組" and v[0] >= 200), reverse=True)
        meta["よく出る組の数"] = len(big)
        meta["残りやすい組"] = [[h, p, c, round(r, 4)] for r, h, p, c in big[:20]]
        meta["残りにくい組"] = [[h, p, c, round(r, 4)] for r, h, p, c in big[20:][-20:]]   # 残りやすい方と重ねない
        meta["助詞ごと"] = sorted(([k[1], v[0], round(v[1] / v[0], 4)] for k, v in cnt.items() if k[0] == "助" and v[0] >= 200), key=lambda x: -x[2])
        save_counts(a.counts, cnt, meta)
        print(json.dumps(meta, ensure_ascii=False), flush=True)
        return
    cnt, meta = load_counts(a.counts)
    qs = S.read_items(a.items)
    sents = {sid: toks for _, sid, toks in M.read_sents(a.conllu)}
    for q in qs:
        for k in ("A", "B"):
            q["候補"][k] = dict(q["候補"][k], 元=(q["問"], "候補" + k))
    powers = tuple(float(x) for x in a.powers.split(","))

    def world(items):
        moved = {(q["問"], "候補" + k): q["候補"][k]["元"] for q in items for k in ("A", "B")}

        def toks_of(qid, role, row):
            if role != "履歴":
                qid, role = moved[(qid, role)]
            return sents[f"{qid}|{role}|{row}"]
        return M.measure(items, toks_of, cnt, powers, a.half)

    res = dict(表=os.path.basename(a.items), 数え=dict(K=meta["K"], shift=meta["shift"], 全部の割合=meta["全部の割合"]), 本番=world(qs), 確かめの世界=world(K.swapped(qs)))
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for n, x in res["本番"]["読み方"].items():
        print(f"{n}\t{x['当たり']:.3f}\t同点 {x['同点']}\t{x['条件ごと']}\t確かめ {res['確かめの世界']['読み方'][n]['当たり']:.3f}", flush=True)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
