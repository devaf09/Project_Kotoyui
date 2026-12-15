"""記録の文の読みに 2 つの規則を足した時の切り分け（研究担当 #1207、468 節の次の候補（1）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_ask_record_rules_run.py --out 出力.json

材料は 467 節の表 5 文と問い 8 問のまま（測った後に外れた 3 文の係り受けを見ているので、開発用）。
問いの読み v0・入口・部品は変えない。記録の文の読みだけを、この道具の中で 4 通りに替える（足す規則 0/1/1/2）:
  現状        既定の読みのまま。
  何か        規則 1: 物 に入った語が PRON で格助詞「か」が付くなら、物 を空にする（不定の「何か」を物の名にしない）。
  先の候補    規則 2: 先 が空の時、述語に直に付く PRON に obl で係る名詞のうち、格助詞が に・へ の物を 先 にする（「鞄にも何か」）。
  両方        規則 1 と 2。
数える物: 行ごとの読みと表への入り方（現状からの変化、既に読めていた値が変わった数）、問いごと・渡し方ごと（手・問いの読み v0）の
  開くべき行の開閉（開いた・余分・取りこぼし）、表からの回答。有無の問いの答えは別に並べる（「有り」が消えれば退行）。
実際の聞き返しの文は作らない。手で置いた値: 規則 1・2（格助詞 か、に・へ、品詞 PRON）。乱数なし。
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
import i49_time_slot as TS  # noqa: E402
import kotoyui_ask_entry_run as E  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402
import kotoyui_ask_question_unseen_run as U  # noqa: E402

VERSION = "記録の文の読みの規則の切り分け v0"
ARMS = {"現状": (False, False), "何か": (True, False), "先の候補": (False, True), "両方": (True, True)}


def _case(t, kids):
    return [c[1] for c in kids.get(t[0], []) if c[4] == "case"]


def read_rec(toks, rule1, rule2):
    r = dict(LE.read(toks))
    by = {t[0]: t for t in toks}
    kids = TS._kids(toks)
    verb = next((t for t in toks if t[3] == 0 and t[2] == "VERB"), None)
    if verb is None:
        return r
    ch = kids.get(verb[0], [])
    if rule1:
        th = next((c for c in ch if c[4] == "obj"), None) or next((c for c in ch if c[4] == "nsubj"), None)
        if th is not None and th[2] == "PRON" and "か" in _case(th, kids):
            r["物"] = None
    if rule2 and r.get("先") in (None, ""):
        for p in ch:
            if p[2] != "PRON":
                continue
            g = next((g for g in kids.get(p[0], []) if g[4] == "obl" and set(_case(g, kids)) & {"に", "へ"}), None)
            if g is not None:
                r["先"] = LE._phrase(g, by, kids)
                break
    return r


def run(parse):
    toks = [parse(s) for s in U.LEDGER]
    qtoks = [(name, parse(s), want, need) for name, s, want, need, _ in U.QUESTIONS]
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 組={})
    base = None
    for arm, (r1, r2) in ARMS.items():
        L, rows = E.build([read_rec(t, r1, r2) for t in toks])
        if base is None:
            base = rows
        changed = []
        for x, b in zip(rows, base):
            diff = {k: [b["読み"][k], x["読み"][k]] for k in x["読み"] if x["読み"][k] != b["読み"][k]}
            if diff:
                changed.append(dict(行=x["行"], 変化=diff, 読めていた値が変わった=sum(v[0] not in (None, "") for v in diff.values())))
        one = dict(規則=dict(何か=r1, 先の候補=r2), 行=rows, 件数=L.count(), 現状からの変化=changed, 問い={})
        tot = {}
        for name, qt, want, need in qtoks:
            qr = Q.read_q(qt)
            arms = dict(手=dict(欄=want["欄"], 値=dict(want["値"])) if want["欄"] != "確認" else None,
                        問いの読み=dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None)
            one["問い"][name] = {}
            for a, q in arms.items():
                got = Q.answer(L, rows, q)
                sc = E.score(got["開いた"], need, [])
                one["問い"][name][a] = dict(表からの回答=got["表からの回答"], 開いた=got["開いた"], 余分=sc["余分"], 取りこぼし=sc["取りこぼし"])
                t = tot.setdefault(a, dict(開くべき=0, 開いた=0, 余分=0, 取りこぼし=0))
                t["開くべき"] += len(need)
                t["開いた"] += len(got["開いた"])
                t["余分"] += len(sc["余分"])
                t["取りこぼし"] += len(sc["取りこぼし"])
        one["合計"] = tot
        res["組"][arm] = one
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / %s / 出力 sha256 %s\n" % (VERSION, Q.VERSION, LE.VERSION,
                                               hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for arm, v in res["組"].items():
        w(dict(組=arm, 行=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"]] for x in v["行"]],
               件数=v["件数"], 現状からの変化=v["現状からの変化"]))
        for name, y in v["問い"].items():
            w(dict(組=arm, 問い=name, **y))
        w(dict(組=arm, 合計=v["合計"]))


if __name__ == "__main__":
    main()
