"""入れ物の語の置き場所の 9 文と、23日目 の追加の観測（研究担当 #1128、440 節の候補（1）、測る側の claude、開発用、1 回）。部品は変えない。

  python tools/kotoyui_container_word_run.py --lines 資料.json --mask 伏せの表.json --out 出力.json [--third 缶]

文の型（日は「23日目に、」の形に固定）:
  ①  23日目に、物Aを X から 場所B へ移しました。   正 (23, X, 場所B)
  ②  23日目に、物Aを 鞄 から X へ移しました。     正 (23, 鞄, X)
  ③  23日目に、物Aを X へ移しました。             正 (23, 元なし, X)（② から 元 を省いた対）
X は 入れ物E・場所C・3 つ目の入れ物の語（既定は 缶。資料に出ない語として測る側が置いた）。9 文。
各文で、既定（入口 v0.2）と診断（437 節の読み）の 物・元・先・日・実行 が正と合うか、表への入り方、物の頭・X の語・から の語の
品詞と掛かり方と掛かる先（439 節の detail）を残す。X を替えて合う・合わないが入れ替わった欄を「反転」として並べる。
23日目 の追加の観測（元の 5 問とは別に数える）: 混在の版で、今の決まりと保留（から が在って 元 が無ければ保留）の表に、
23日目 の 物A の所在を問い、答えと根拠を残す（正は 3 行の 入れ物E）。手渡しの表の答えも並べる。
手で置いた値: 文の型 3 つ、日（23）、3 つ目の語、保留の決まり、437 節の採点側の表・診断の決まり。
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
import i49_ledger_entry as LE  # noqa: E402
import i49_place_ledger as PL  # noqa: E402
import kotoyui_date_form_variants_run as V  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402

VERSION = "入れ物の語の置き場所 v0.1"
FRAMES = (("①", "23日目に、{物}を{X}から{B}へ移しました。", lambda x: (23, x, "場所B")),
          ("②", "23日目に、{物}を{K}から{X}へ移しました。", lambda x: (23, "鞄", x)),
          ("③", "23日目に、{物}を{X}へ移しました。", lambda x: (23, None, x)))
FIELDS = ("物", "元", "先", "日", "実行")


def flips(rows):
    out = []
    for f, _, _ in FRAMES:
        rs = [r for r in rows if r["型"] == f]
        for arm in ("既定", "診断"):
            for k in FIELDS:
                vals = {r["X"]: r[arm]["合う"][k] for r in rs}
                if len(set(vals.values())) > 1:
                    out.append(dict(型=f, 読み方=arm, 欄=k, 合う=vals))
    return out


def ask23(v, parse, um):
    hand = PL.PlaceLedger()
    for i, (d, src, dst) in P.TRUTH.items():
        (hand.move("H-%d" % i, "物A", src, dst, d, "手渡し") if src else hand.record("H-%d" % i, "物A", dst, d, "手渡し"))
    out = dict(正="入れ物E", 手渡し=hand.at("物A", 23))
    for arm, reader in (("既定", LE.read), ("診断", P.diag)):
        A, B = PL.PlaceLedger(), PL.PlaceLedger()
        for i, s in enumerate(v["lines"], 1):
            toks = parse(s)
            r = um(reader(toks))
            has_kara = any(t[1] == "から" and t[4] == "case" for t in toks)
            rid = "%s-%d" % (v["id"], i)
            P.put(A, rid, r)
            V.put_hold(B, rid, r, has_kara)
        out[arm] = dict(今の決まり=A.at("物A", 23), 保留=B.at("物A", 23))
    return out


def run(versions, mask, parse, third="缶"):
    def um(x):
        if isinstance(x, dict):
            return {um(k): um(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [um(v) for v in x]
        if isinstance(x, str):
            for real, s in sorted(mask.items(), key=lambda kv: -len(kv[0])):
                x = x.replace(real, s)
        return x
    real = {v: k for k, v in mask.items()}
    front, back, mix = V.pick(versions)
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION, P.VERSION, V.VERSION], 見分けた版=dict(前=front["id"], 後=back["id"], 混在=mix and mix["id"]),
               三つ目の語=third, 文=[], 反転=[], 二十三日目=None)
    for name, tpl, truth in FRAMES:
        for x in ("入れ物E", "場所C", third):
            s = tpl.format(物=real.get("物A", "物A"), X=real.get(x, x), B=real.get("場所B", "場所B"), K=real.get("鞄", "鞄"))
            row = V.single("W-" + name, s, truth(x), parse, um)
            res["文"].append(dict(型=name, X=x, **row))
    res["反転"] = flips(res["文"])
    if mix is not None:
        res["二十三日目"] = ask23(mix, parse, um)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--mask", required=True, help="{元の語: 記号}")
    ap.add_argument("--out", required=True)
    ap.add_argument("--third", default="缶")
    a = ap.parse_args()
    with open(a.lines, encoding="utf-8") as f:
        versions = json.load(f)
    with open(a.mask, encoding="utf-8") as f:
        mask = json.load(f)
    import kotoyui_parser as KP
    res = run(versions, mask, KP.make(), a.third)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]), sha)).encode("utf-8"))
    w(res["見分けた版"])
    for x in res["文"]:
        ob = x["観測"]
        w(dict(型=x["型"], X=x["X"], 根=ob["根"], 物の頭=ob["物の頭"], から=ob["から"], 日の句の頭=ob["日の句の頭"],
               既定=[x["既定"]["読み"], x["既定"]["合う"], x["既定"]["表"]], 診断=[x["診断"]["読み"], x["診断"]["合う"], x["診断"]["表"]],
               語=[t for t in ob["語"] if t[1] not in ("、", "。")]))
    for f in res["反転"]:
        w(dict(反転=f))
    w(dict(二十三日目=res["二十三日目"]))


if __name__ == "__main__":
    main()
