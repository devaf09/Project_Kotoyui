"""保存した語板を読み、時点の無い空所の問いの点を、所在の表の答えの横の参考欄に置く（研究担当 #1112・#1114、432 節の候補（1）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_board_ledger_ref_run.py --conllu 文.conllu --content 内容語の板.json --func 機能語の板.json \
      --board board.pkl --words 語.json --out 出力.json [--train 50000 --D 8192]

語板（語板の状態の保存 v0.2）は、学んだ時と同じ材料から語の板（S）と詰め物の表（fill）を作り直して読む。作り方は学んだ時の道具と同じ:
  文の id の crc32 を 20 で割った余りが 0 の文を試しに除き、残りの最後の 2,000 文を取りおき、その前の先頭 train 文を学びの文として fill.see に通す。
  読む時に kotoyui_board_state.load(check=True) が、ファイルの sha256・材料の印・番号の表・詰め物の表を照らす（違えば止まり、原因を残す）。
語板の問いは「内容語の並びの間（詰め物）の空所」で、内容語そのものを候補に取る口は無い（432 節の段 2）。なので時点の無い問いを 1 つの形で読む:
  「{物}は {X} に ある。」（内容語の並び [物, X, ある]、詰め物 [は, に, 。]）を X = 入れ物A・鞄 の 2 通りで作り、間ごとの元の詰め物の点（今の点）と順位、
  3 つの間の点の和（文の点）を出す。これは「どちらの文の方が語板にとって自然か」で、所在の答えではない。
所在の表（v0.2）は 406 節の 2 組を手で渡して作り、今・0日目・1日目・2日目・3日目 の答えと根拠を出す。語板の点は、どの時点にも同じ 1 つの参考欄として並べ、表の答え・根拠には混ぜない。
語は --words の 物・入れ物A（PC の語）。鞄・ある は元の字のまま。出力では 物A・入れ物A に戻す。
手で置いた値: 問いの文の形（は・に・。と ある）、学びの文の分け方（学んだ時の道具に合わせる）。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
for d in (os.path.join(HERE, "..", "intervention", "past"), os.path.join(HERE, "..", "intervention"), HERE):
    sys.path.insert(0, d)
import i49_place_ledger as PL  # noqa: E402
import kotoyui_place_ledger_run as P  # noqa: E402

VERSION = "保存した語板と所在の表の参考欄 v0.1"
CASES = ("移動→3日目戻し", "訂正→3日目戻し")
GAPS = ["は", "に", "。"]


def ledger_rows():
    out = {}
    for c in CASES:
        L = PL.PlaceLedger()
        for s in P.CASES[c]:
            P.apply(L, s)
        out[c] = []
        for name, d in P.ASK:
            r = L.at("物A", d)
            out[c].append(dict(問い=name, 結果=r["結果"], 答え=r["答え"], 根拠=[list(x) for x in r["根拠"]]))
    return out


def board_ref(m, S, made_items, words):
    import numpy as np
    thing = words["物"]
    res = dict(収録={k: (v in S.cb) for k, v in (("物A", thing), ("入れ物A", words["入れ物A"]), ("鞄", "鞄"), ("ある", "ある"))}, 文={})
    for name, place in (("入れ物A", words["入れ物A"]), ("鞄", "鞄")):
        keys = [(thing, "NOUN"), (place, "NOUN"), ("ある", "VERB")]
        xs = made_items(S, keys, GAPS, mk=())
        fic = m.who.fiction(keys)
        gaps, total = [], 0.0
        for x in xs:
            g = m.gap_scores(keys, x, fic)
            now = g["今"]
            y = m.cid(x["y"])
            rank = int((now > now[y]).sum()) + 1
            top = [m.pg.cls[i] if m.pg.cls[i] is not None else "その他" for i in np.argsort(-now)[:3]]
            gaps.append(dict(間=x["i"], 元の詰め物=x["y"], 候補の中か=y != m.nc - 1, 今の点=round(float(now[y]), 4), 順位=rank, 上位3=top))
            total += float(now[y])
        res["文"][name] = dict(間=gaps, 文の点=round(total, 4))
    a, b = res["文"]["入れ物A"]["文の点"], res["文"]["鞄"]["文の点"]
    res["点の高い方"] = "入れ物A" if a > b else "鞄" if b > a else "同点"
    return res


def run(a, words):
    import i48ab_long_grain as G
    import i48ad_lookahead as AD
    import kotoyui_board_state as ST
    from i48ak_teach import made_items
    out = dict(版=VERSION, 所在の表=PL.VERSION, 語板の保存=ST.VERSION, 時間={}, 照合=None)
    t0 = time.time()
    sents = G.read_conllu(a.conllu)
    tr_all = [s for s in sents if zlib.crc32(s["id"].encode()) % 20 != 0]
    tr = tr_all[:-2000][: a.train]
    with open(a.content, encoding="utf-8") as f:
        cb = json.load(f)
    with open(a.func, encoding="utf-8") as f:
        func = G.Func(json.load(f))
    S = G.AttrSpace(cb, func, a.D, bands=("B", "C", "D", "E", "G"))
    fill = AD.Fill(S)
    for s in tr:
        fill.see(s)
    out["時間"]["材料から作る"] = round(time.time() - t0, 1)
    out["学びの文"] = len(tr)
    t1 = time.time()
    try:
        m = ST.load(a.board, S, fill, check=True)
        m.refresh()
        out["照合"] = dict(通った=True)
    except (AssertionError, Exception) as e:  # 読めなければ原因を残して止める（表の側は出す）
        out["照合"] = dict(通った=False, 種類=type(e).__name__, 理由=str(e)[:300])
        out["所在の表の答え"] = ledger_rows()
        return out
    out["時間"]["読み"] = round(time.time() - t1, 1)
    out["型"] = type(m).__name__
    t2 = time.time()
    ref = board_ref(m, S, made_items, words)
    out["時間"]["問い"] = round(time.time() - t2, 2)
    rows = ledger_rows()
    for c in rows:
        for r in rows[c]:
            r["語板の参考（時点なし、同じ 1 つ）"] = ref["点の高い方"]
    out["所在の表の答え"] = rows
    out["語板の参考欄"] = ref
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("conllu", "content", "func", "board", "words", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--train", type=int, default=50000)
    ap.add_argument("--D", type=int, default=8192)
    a = ap.parse_args()
    with open(a.words, encoding="utf-8") as f:
        words = json.load(f)
    res = run(a, words)
    sym = {words["物"]: "物A", words["入れ物A"]: "入れ物A"}

    def deep(x):
        if isinstance(x, dict):
            return {deep(k): deep(v) for k, v in x.items()}
        if isinstance(x, list):
            return [deep(v) for v in x]
        if isinstance(x, str):
            for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
                x = x.replace(real, s)
        return x
    res = deep(res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, sha)).encode("utf-8"))
    for k in ("照合", "型", "時間", "学びの文"):
        o.write((json.dumps({k: res.get(k)}, ensure_ascii=False) + "\n").encode("utf-8"))
    if "語板の参考欄" in res:
        o.write((json.dumps(dict(語板の参考欄=res["語板の参考欄"]), ensure_ascii=False) + "\n").encode("utf-8"))
    for c, rows in res["所在の表の答え"].items():
        for r in rows:
            o.write((json.dumps(dict(場合=c, **r), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
