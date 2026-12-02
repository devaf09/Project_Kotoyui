"""I49zzzzz 段 8 の続き（掲示板 #158）を資料に掛ける道具。資料は掲示板の中だけで、ここには番号と数だけを残す。

1) 確かめと出力を固める（採点表は使わない）:
   python tools/i49zzzzz_reread_context_run.py --pairs <会話の表.tsv> --out <出力.json>
   → 資料の確かめ（文は出さない）と、会話 × 方式ごとの 選んだ番号・点・見た発話の数・答え。出力の sha256 を出す。
2) 固めた後に採点:
   python tools/i49zzzzz_reread_context_run.py --pairs <会話の表.tsv> --fixed <出力.json> --gold <採点表.tsv>
   → 方式ごとの根拠の当たり / 保留 / 外れ、対ごとの両版の当たり、参照（正しい行を渡す）の答えと採点表の expected。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_reread_context as C  # noqa: E402


def read_gold(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            if line.strip():
                c = line.rstrip("\n").split("\t")
                out[c[0]] = dict(zip(head[1:], c[1:]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--out")
    ap.add_argument("--fixed")
    ap.add_argument("--gold")
    ap.add_argument("--cands", default="3,6")
    ap.add_argument("--pair_key", default=None, help="会話の名前から対の名前を作る区切り（例 _ なら最後の _ より前）。無ければ対は採点表の列 pair か、会話の名前の最後の小文字 1 字を落とした物")
    a = ap.parse_args()
    cands = tuple(int(x) for x in a.cands.split(","))
    convs = C.load(a.pairs)
    if a.out:
        res = C.run_all(convs, cands)
        body = json.dumps(dict(資料の確かめ=C.check_material(convs, cands), 出力=res), ensure_ascii=False, indent=1, sort_keys=True)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(body + "\n")
        print(json.dumps(C.check_material(convs, cands), ensure_ascii=False))
        print("出力の sha256:", hashlib.sha256((body + "\n").encode("utf-8")).hexdigest())
        return
    raw = open(a.fixed, encoding="utf-8").read()
    print("固めた出力の sha256:", hashlib.sha256(raw.encode("utf-8")).hexdigest())
    res = {k: {m: dict(v, 選んだ番号=v["選んだ番号"]) for m, v in d.items()} for k, d in json.loads(raw)["出力"].items()}
    gold = read_gold(a.gold)
    sc = C.score(res, gold)
    if a.pair_key:
        pair_of = {k: k.rsplit(a.pair_key, 1)[0] for k in res}
    else:
        # 採点表に pair の列が無ければ、会話の名前の最後の小文字 1 字（版の印 a / b）を落とした物を対の名前にする（run の後で直した。#158 の資料は P1a・P1b …）
        pair_of = {k: gold[k].get("pair", k[:-1] if k[-1:].islower() and len(k) > 1 else k) for k in res}
    out = {}
    for m, v in sc.items():
        both, n = C.pairs_both(v["行ごと"], pair_of)
        out[m] = dict(当たり=v["当たり"], 保留=v["保留"], 外れ=v["外れ"], 両版の当たり=f"{both} / {n}", 行ごと=v["行ごと"])
    ref = {}
    for k, rows in convs.items():
        t = int(gold[k]["target_evidence_turn"])
        ref[k] = dict(参照の答え=C.answer(rows, t), expected=gold[k].get("expected"), shared_line_use=gold[k].get("shared_line_use"))
    print(json.dumps(dict(採点=out, 対=pair_of, 参照=ref), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
