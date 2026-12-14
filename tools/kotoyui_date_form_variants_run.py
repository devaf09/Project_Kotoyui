"""日付の形の変種と保留の仮集計（研究担当 #1125、438 節の候補（1）、測る側の claude、開発用、1 回）。部品は変えない。

  python tools/kotoyui_date_form_variants_run.py --lines 資料.json --mask 伏せの表.json --out 出力.json

資料・伏せの表は 437 節と同じ（kotoyui_place_time_position_run の入力）。版の見分け: 文頭が「N日目、」の行が最も多い版を 前、
「のは」を含む行が最も多い版を 後、残りを 混在 とする（見分けた id を出力に残す）。
単文の診断（履歴に混ぜない。1 文ずつ空の表で読む）:
  対象      前の版の 1・3・6・8・9 行（1 行は成功の対照）。
  4 つの形  文頭の「N日目、」を「N日目、」「N日目に、」「N日目に」「N日目」に替える（ほかは変えない）。
  元の交替  6 行の 入れ物E（元）を 場所C に替えた対（正は 30日目、場所C → 入れ物A）を同じ 4 形で。
  元なし    3 行から「から」の句（から の掛かる語の部分木）を除いた対照（正は 23日目、元なし、先 入れ物E）を同じ 4 形で。
各文で、既定（入口 v0.2）と診断（437 節の読み）の 物・元・先・日・実行 が正と合うか、表に入るか（put の結果）、
物の頭の品詞・掛かり方・掛かる先、から の掛かる語と掛かり方・掛かる先、日の句の頭の掛かり方・掛かる先、語ごとの品詞と掛かり方（全部）を残す。
保留の仮集計（横で数えるだけ、入口は変えない）: 3 版それぞれで、文に から が在るのに 元 が取れない行を表に入れず保留にした読みを、
既定・診断に並べ、問いの答えと、保留で失った行（先と日が正しかった物）・避けた誤った記録を数える。
問いの文の観測: 35日目 を資料の文末「ありますか」と道具の型「ありましたか」の両方で解析し、取れた日と根を残す。
手で置いた値: 4 つの形、対象の行、交替の語（入れ物E → 場所C）、元なしの作り方（から の句を除く）、保留の決まり（から が在って元が無い）、
437 節の採点側の表・問い・診断の決まり。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49_place_ledger as PL  # noqa: E402
import i49_time_slot as TS  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402

VERSION = "日付の形の変種と保留の仮集計 v0.1"
TARGET = (1, 3, 6, 8, 9)
FORMS = ("、", "に、", "に", "")
HEAD = re.compile(r"^(\d+)日目、")
QS = ("{d}日目、{物}はどこにありますか？", "{d}日目、{物}はどこにありましたか？")


def pick(versions):
    front = max(versions, key=lambda v: sum(bool(HEAD.match(s)) for s in v["lines"]))
    back = max((v for v in versions if v is not front), key=lambda v: sum("のは" in s for s in v["lines"]))
    mix = next((v for v in versions if v is not front and v is not back), None)
    return front, back, mix


def drop_from(s, toks):
    """から の掛かる語の部分木（から を含む）を文から除く。から が無ければ None。"""
    kids = TS._kids(toks)
    k = next((t for t in toks if t[1] == "から" and t[4] == "case"), None)
    if k is None:
        return None
    sub = set(TS._sub(k[3], kids)) | {k[0]}
    cut = "".join(t[5] for t in toks if t[0] in sub)
    return s.replace(cut, "", 1) if cut and cut in s else None


def detail(toks):
    by, kids = {t[0]: t for t in toks}, TS._kids(toks)

    def at(t):
        h = by.get(t[3])
        return dict(語=t[5], 品詞=t[2], 掛かり方=t[4], 掛かる先=h[5] if h else "根", 掛かる先の品詞=h[2] if h else None)
    a = LE.read(toks)
    verb = next((t for t in toks if t[1] == a["主な述語"]), None) if a["主な述語"] else None
    thing = None
    if verb is not None:
        ch = kids.get(verb[0], [])
        thing = next((c for c in ch if c[4] == "obj"), None) or next((c for c in ch if c[4] == "nsubj"), None)
    kara = [at(by[t[3]]) for t in toks if t[1] == "から" and t[4] == "case" and t[3] in by]
    day = []
    for t in toks:
        if t[2] == "NUM":
            h = t
            while h[3] in by and (by[h[3]][1] in ("日", "目") or h[4] == "compound"):
                h = by[h[3]]
            day.append(at(h))
    return dict(根=next((t[5] for t in toks if t[3] == 0), None), 物の頭=at(thing) if thing else None, から=kara, 日の句の頭=day,
                語=[[t[0], t[5], t[2], t[4], t[3]] for t in toks])


def judge(r, truth):
    d, src, dst = truth
    return dict(物=r.get("物") == "物A", 元=r.get("元") == src, 先=r.get("先") == dst, 日=r.get("日") == d, 実行=bool(r.get("実行")))


def single(rid, s, truth, parse, um):
    toks = parse(s)
    out = dict(文=um(s), 正=list(truth), 観測=um(detail(toks)))
    for arm, r in (("既定", LE.read(toks)), ("診断", P.diag(toks))):
        r = um(r)
        L = PL.PlaceLedger()
        out[arm] = dict(読み={k: r.get(k) for k in ("物", "元", "先", "日", "日の出所", "実行")}, 合う=judge(r, truth), 表=P.put(L, rid, r))
    return out


def put_hold(L, rid, r, has_kara):
    if has_kara and not r.get("元"):
        return dict(結果="保留（から が在って元なし）")
    return P.put(L, rid, r)


def hold_tally(v, parse, um):
    out = {}
    for arm, reader in (("既定", LE.read), ("診断", P.diag)):
        A, B, lost, avoided = PL.PlaceLedger(), PL.PlaceLedger(), [], []
        for i, s in enumerate(v["lines"], 1):
            toks = parse(s)
            r = um(reader(toks))
            has_kara = any(t[1] == "から" and t[4] == "case" for t in toks)
            rid = "%s-%d" % (v["id"], i)
            a = P.put(A, rid, r)
            b = put_hold(B, rid, r, has_kara)
            if a["結果"] == "記録" and b["結果"] != "記録":
                d, src, dst = P.TRUTH[i]
                (avoided if (r.get("元"), r.get("先"), r.get("日")) != (src, dst, d) else lost).append(
                    dict(行=i, 読み=[r.get("日"), r.get("元"), r.get("先")], 正=[d, src, dst],
                         先と日は正しい=(r.get("先"), r.get("日")) == (dst, d)))
        qa, na = P.score(A)
        qb, nb = P.score(B)
        out[arm] = dict(今の決まり=dict(数え=na, 誤った記録=P.wrong_rows(A), 問い=qa),
                        保留=dict(数え=nb, 誤った記録=P.wrong_rows(B), 問い=qb), 保留で避けた行=avoided, 保留で失った行=lost)
    return out


def run(versions, mask, parse):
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
    front, back, mix = pick(versions)
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION, TS.VERSION, P.VERSION], 見分けた版=dict(前=front["id"], 後=back["id"], 混在=mix and mix["id"]),
               変種=[], 保留の仮集計={}, 問いの解析=[])
    for i in TARGET:
        s0 = front["lines"][i - 1]
        m = HEAD.match(s0)
        if not m:
            res["変種"].append(dict(行=i, 組="元の文", 形=None, 結果="文頭が N日目、 でない", 文=um(s0)))
            continue
        rest = s0[m.end():]
        sets = [("元の文", rest, P.TRUTH[i])]
        if i == 6 and "入れ物E" in real and "場所C" in real:
            sets.append(("元の交替", rest.replace(real["入れ物E"], real["場所C"]), (30, "場所C", "入れ物A")))
        if i == 3:
            cut = drop_from(rest, parse(rest))
            sets.append(("元なし", cut, (23, None, "入れ物E")) if cut else ("元なし", None, None))
        for name, body, truth in sets:
            for f in FORMS:
                if body is None:
                    res["変種"].append(dict(行=i, 組=name, 形=f, 結果="作れない"))
                    continue
                s = "%s日目%s%s" % (m.group(1), f, body)
                res["変種"].append(dict(行=i, 組=name, 形="N日目" + f, **single("V-%d" % i, s, truth, parse, um)))
    for v in (front, back, mix):
        if v is not None:
            res["保留の仮集計"][v["id"]] = hold_tally(v, parse, um)
    for q in QS:
        s = q.format(d=35, 物=real.get("物A", "物A"))
        toks = parse(s)
        res["問いの解析"].append(um(dict(文=s, 文の中の日=P.first_day(toks), 根=next((t[1] for t in toks if t[3] == 0), None))))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--mask", required=True, help="{元の語: 記号}")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.lines, encoding="utf-8") as f:
        versions = json.load(f)
    with open(a.mask, encoding="utf-8") as f:
        mask = json.load(f)
    import kotoyui_parser as KP
    res = run(versions, mask, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]), sha)).encode("utf-8"))
    w(res["見分けた版"])
    for x in res["変種"]:
        if "既定" not in x:
            w(x)
            continue
        ob = x["観測"]
        w(dict(行=x["行"], 組=x["組"], 形=x["形"], 根=ob["根"], 物の頭=ob["物の頭"], から=ob["から"], 日の句の頭=ob["日の句の頭"],
               既定=[x["既定"]["読み"], x["既定"]["合う"], x["既定"]["表"]], 診断=[x["診断"]["読み"], x["診断"]["合う"], x["診断"]["表"]]))
    for vid, t in res["保留の仮集計"].items():
        for arm, y in t.items():
            w(dict(版=vid, 読み方=arm, 今=y["今の決まり"]["数え"], 今の誤り=len(y["今の決まり"]["誤った記録"]), 保留=y["保留"]["数え"],
                   保留の誤り=len(y["保留"]["誤った記録"]), 避けた=y["保留で避けた行"], 失った=y["保留で失った行"],
                   問い=[(q["問いの日"], q["得た"]) for q in y["保留"]["問い"]]))
    for q in res["問いの解析"]:
        w(q)


if __name__ == "__main__":
    main()
