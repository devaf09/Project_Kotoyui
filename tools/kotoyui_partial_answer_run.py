"""部分的に読めた時の答えと聞き返し（研究担当 #1131、442 節の候補（1）、測る側の claude、開発用、1 回）。部品は変えない。

  python tools/kotoyui_partial_answer_run.py --lines 資料.json --mask 伏せの表.json --out 出力.json

資料・伏せの表は 437 節と同じ。3 版 × 2 つの読み方（既定・診断、437 節）で、今の決まりの表を作り、5 問（0・6・10・20・35日目）に答える。
3 つの層を分けて残す（本体の決まりには足さない）:
  現行の出力  表の at の答え（確定・不明）と根拠。
  開いた問いの核で出せる物  開いた問い v0.1（kotoyui_open_question_core）は「基準を要る語」の不足を扱う物で、所在の記録の表とは繋がっていない。
              この道具では繋がず、「接続なし」とだけ書く（出せる物は無い）。
  採点側で仮に選んだ対応  表に入らなかった行と、から が在るのに 元 が取れずに入った行を「不足の行」とし、読めた日（無ければ 日不明）を添える。
              問いの日に関わる不足の行 = 読めた日が、答えの根拠の日より後で問いの日以下、または日不明。未来の行（問いの日より後）と、根拠より前の行は関わらない。
              関わる不足の行が無ければ 回答（現行の答え）。在れば、答えが在る時は「最後に確認できたのは X（N日目）」と答え、再確認の候補を 1 つ添える
              （物 が欠けた行は 物A と結び付けない。「物の分からない記録」とだけ書く）。答えが無ければ 不明 と再確認の候補。
  比べ（素朴な聞き返し）: 不足の行が 1 つでも在れば、関わるかに依らず全部を聞き返す形。未来の行・根拠より前の行・物の欠けた行で増える質問の数を数える。
採点（読みには渡さない）: 回答の正誤、適切な不明、古い断定（現行が確定で外れ。関わる不足の行が在って「最後の確認」に和らげられたか）、
  不要な質問（再確認の候補を添えたが、現行の答えが正しかった問い）。
補助の問い（各問い独立）:
  混在の版の 23日目 で「移動後はどこ？」（表の答え）と「どこから移した？」（根拠の行の 元。空で、文に から が在れば「原文の読み直し候補」、無ければ「不明（書かれていない）」）。
  元なしの文「23日目に、物Aを場所Cへ移しました。」（442 節の ③ 場所C）を 1 文だけの表で読み、同じ 2 問。
手で置いた値: 不足の行の決め方、関わる範囲（根拠の日より後・問いの日以下・日不明）、返事の 3 つの形、437 節の採点側の表・問い・診断の決まり。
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

VERSION = "部分的に読めた時の答えと聞き返し v0.1"
CORE = "接続なし（開いた問い v0.1 は所在の記録の表と繋がっていない）"
EXTRA = "23日目に、{物}を{C}へ移しました。"


def build(v, reader, parse, um):
    L, short, rows = PL.PlaceLedger(), [], {}
    for i, s in enumerate(v["lines"], 1):
        toks = parse(s)
        r = um(reader(toks))
        kara = any(t[1] == "から" and t[4] == "case" for t in toks)
        rid = "%s-%d" % (v["id"], i)
        got = P.put(L, rid, r)
        rows[rid] = dict(読み=r, から=kara)
        if got["結果"] != "記録":
            short.append(dict(行=i, 日=r.get("日"), 足りない=got["足りない"], 物が欠けた="物" in got["足りない"]))
        elif kara and not r.get("元"):
            short.append(dict(行=i, 日=r.get("日"), 足りない=["元（から が在る）"], 物が欠けた=False))
    return L, short, rows


def respond(L, short, day):
    now = L.at("物A", day)
    ev_day = max((d for _, d in now["根拠"]), default=None) if now["結果"] == "確定" else None
    rel, fut, old = [], [], []
    for s in short:
        if s["日"] is None or (s["日"] <= day and (ev_day is None or s["日"] > ev_day)):
            rel.append(s)
        elif s["日"] > day:
            fut.append(s)
        else:
            old.append(s)
    if not rel:
        form = "回答" if now["結果"] == "確定" else "不明"
        text = now["答え"] if form == "回答" else "分かりません"
    elif now["結果"] == "確定":
        form, text = "最後の確認", "最後に確認できたのは %s（%d日目）" % (now["答え"], ev_day)
    else:
        form, text = "不明", "分かりません"
    ask = None
    if rel:
        s = rel[0]
        what = "物の分からない記録" if s["物が欠けた"] else "物A の記録"
        ask = "%s（%s行、%s）の %s を確かめたい" % (what, s["行"], ("%d日目" % s["日"]) if s["日"] is not None else "日不明", "・".join(s["足りない"]))
    return dict(問いの日=day, 現行=dict(結果=now["結果"], 答え=now["答え"], 根拠=now["根拠"]), 開いた問いの核=CORE,
                仮の対応=dict(形=form, 返事=text, 再確認の候補=ask, 関わる不足=[s["行"] for s in rel]),
                素朴な聞き返し=len(short), 関わらない不足=dict(未来の行=[s["行"] for s in fut], 根拠より前=[s["行"] for s in old]))


def grade(res):
    n = dict(回答の正=0, 回答の誤=0, 適切な不明=0, 最後の確認=0, 古い断定=0, 和らげた古い断定=0, 不要な質問=0, 素朴な聞き返しの数=0)
    for (d, want, _), r in zip(P.ASK, res):
        now = r["現行"]["答え"] if r["現行"]["結果"] == "確定" else "不明"
        f = r["仮の対応"]["形"]
        n["素朴な聞き返しの数"] += r["素朴な聞き返し"]
        if f == "回答":
            n["回答の正" if now == want else "回答の誤"] += 1
        elif f == "最後の確認":
            n["最後の確認"] += 1
        if f == "不明" and want == "不明":
            n["適切な不明"] += 1
        if r["現行"]["結果"] == "確定" and now != want:
            n["古い断定"] += 1
            n["和らげた古い断定"] += f == "最後の確認"
        if r["仮の対応"]["再確認の候補"] and now == want:
            n["不要な質問"] += 1
        r["正"] = want
    return n


def two_questions(L, rows, day):
    now = L.at("物A", day)
    out = dict(移動後はどこ=now["答え"] if now["結果"] == "確定" else "不明", 根拠=now["根拠"])
    if now["結果"] != "確定":
        out["どこから移した"] = "不明（記録なし）"
        return out
    rid = now["根拠"][0][0]
    r = rows[rid]
    src = r["読み"].get("元")
    out["どこから移した"] = src if src else ("原文の読み直し候補（から が在る）" if r["から"] else "不明（書かれていない）")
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
    front, back, mix = V.pick(versions)
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION, P.VERSION], 見分けた版=dict(前=front["id"], 後=back["id"], 混在=mix and mix["id"]),
               版ごと={}, 補助={})
    for v in (front, back, mix):
        if v is None:
            continue
        res["版ごと"][v["id"]] = {}
        for arm, reader in (("既定", LE.read), ("診断", P.diag)):
            L, short, rows = build(v, reader, parse, um)
            qs = [respond(L, short, d) for d, _, _ in P.ASK]
            res["版ごと"][v["id"]][arm] = dict(不足の行=short, 問い=qs, 数え=grade(qs))
            if v is mix:
                res["補助"]["混在・" + arm] = two_questions(L, rows, 23)
    s = EXTRA.format(物=real.get("物A", "物A"), C=real.get("場所C", "場所C"))
    for arm, reader in (("既定", LE.read), ("診断", P.diag)):
        L, short, rows = build(dict(id="元なし", lines=[s]), reader, parse, um)
        res["補助"]["元なし・" + arm] = dict(文=um(s), 不足の行=short, **two_questions(L, rows, 23))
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
    for vid, arms in res["版ごと"].items():
        for arm, y in arms.items():
            w(dict(版=vid, 読み方=arm, 数え=y["数え"], 不足の行=[(s["行"], s["日"], s["足りない"]) for s in y["不足の行"]]))
            for q in y["問い"]:
                w(dict(版=vid, 読み方=arm, 日=q["問いの日"], 正=q["正"], 現行=(q["現行"]["結果"], q["現行"]["答え"], q["現行"]["根拠"]),
                       仮=(q["仮の対応"]["形"], q["仮の対応"]["返事"], q["仮の対応"]["再確認の候補"]), 関わらない=q["関わらない不足"]))
    for k, x in res["補助"].items():
        w({k: x})


if __name__ == "__main__":
    main()
