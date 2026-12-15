"""先に固定した未見の文で、規則 1〜2 と規則 1〜3（両側）を比べる（研究担当 #1230、478 節の次の候補（1）、測る側の claude、1 回）。

  python tools/kotoyui_ask_unseen3_run.py --out 出力.json

材料（表の文・問い・正しい物・開くべき行・保留の欄の分け方）は、測る側が解析器に通す前にここへ書いて固定した。規則・判断の追加なし。
組: 規則1〜2（記録の読みに規則 1・2）／規則1〜3（それに加えて記録と問いの両方に規則 3）。問いの読みは v0、答え方は 478 節と同じ。
数える物: 問いごとの答え・混入・取りこぼし、開くべき行の参照の成功と余分、各規則が値を変えた行・問いの数、
  規則1〜2 から規則1〜3 への退行（正しかった問いが外れた数）、
  保留の行の欠けた欄ごとに、材料で固定した分け方（原文の読み直しで解ける／相手への聞き返しが要る）。
実際の聞き返しの文は作らない。手で置いた値: 材料・正しい物・開くべき行・欄の分け方。乱数なし。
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
import kotoyui_ask_entry_run as E  # noqa: E402
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402
import kotoyui_ask_record_rules_run as RR  # noqa: E402
import kotoyui_ask_shrink_collision_run as C  # noqa: E402

VERSION = "未見の文で規則 1〜3 を比べる v0"
ARMS = {"規則1〜2": False, "規則1〜3": True}

LEDGER = ["10日に、鍋の中へ手帳を入れた。", "10日に、缶の中へ切手を入れた。", "10日に、鍋の横に傘を置いた。",
          "11日に、瓶にも何か1つ入れた。", "11日に、籠へ皿を入れた。", "12日に、缶の中へ何かを入れた。"]
# 保留に成った時、欠けた欄ごとの分け方（材料で固定）。物は行 4・6 だけ原文に無い。ほかの欄はどの行も原文に在る。
ASK_FIELDS = {4: {"物"}, 6: {"物"}}
QUESTIONS = [
    ("W1 同じ位置の語・鍋の中", "10日に鍋の中に何を入れましたか", ["手帳"], []),
    ("W2 同じ位置の語・缶の中", "10日に缶の中に何を入れましたか", ["切手"], []),
    ("W3 同じ物の別の位置・鍋の横", "10日に鍋の横に何を置きましたか", ["傘"], []),
    ("W4 言い換え・鍋", "10日に鍋に何を入れましたか", ["手帳"], []),
    ("W5 有無・先が疑問の語に係る", "11日に瓶に何か入れましたか？", [], [4]),
    ("W6 有無・同じ日に無関係な記録だけ", "11日に鉢に何か入れましたか？", [], []),
    ("W7 物・物の名が不明", "12日に缶の中に何を入れましたか", [], [6]),
    ("W8 物・明示（対照）", "11日に籠に何を入れましたか", ["皿"], []),
]


def stages(toks):
    base = LE.read(toks)
    r1 = RR.read_rec(toks, True, False)
    r12 = RR.read_rec(toks, True, True)
    r123 = N.read_rec(toks, True)
    return base, r1, r12, r123


def run(parse):
    toks = [parse(s) for s in LEDGER]
    st = [stages(t) for t in toks]
    fired = dict(規則1=[i for i, (b, r1, _, _) in enumerate(st, 1) if b.get("物") != r1.get("物")],
                 規則2=[i for i, (_, r1, r12, _) in enumerate(st, 1) if r1.get("先") != r12.get("先")],
                 規則3_記録=[i for i, (_, _, r12, r123) in enumerate(st, 1) if r12.get("先") != r123.get("先")])
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 組={}, 規則が働いた行=fired)
    q3 = []
    prev_ok = {}
    for arm, r3 in ARMS.items():
        reads = [s[3] if r3 else s[2] for s in st]
        L, rows = E.build(reads)
        for x, r in zip(rows, reads):
            x["読み"]["否定"] = list(r.get("否定") or [])
        held = []
        for x in rows:
            if x["表"]["結果"] != "記録":
                for f in x["表"]["足りない"]:
                    held.append(dict(行=x["行"], 欄=f, 分け方="聞き返しが要る" if f in ASK_FIELDS.get(x["行"], set()) else "読み直しで解ける"))
        one = dict(行=[[x["行"], x["表"]["結果"], x["読み"]["物"], x["読み"]["先"], x["読み"]["日"], x["読み"]["実行"]] for x in rows],
                   件数=L.count(), 保留の欄=held, 問い={})
        t = dict(問い=0, 一致=0, 混入=0, 取りこぼし=0, 開いた総数=0, 開くべき=0, 参照の成功=0, 余分=0, 退行=0)
        for name, s, right, need in QUESTIONS:
            qt = parse(s)
            qr0 = Q.read_q(qt)
            qr = N.read_q(qt, r3)
            if r3 and qr0.get("値") and qr.get("値") and qr0["値"].get("先") != qr["値"].get("先"):
                q3.append(name)
            q = dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None
            if q is None:
                got = dict(答え=None, 開いた=[])
            elif q["欄"] == "有無":
                ref = X.refer(L, rows, q)
                got = dict(答え=dict(有無=ref["答え"], 物=ref["物"]), 開いた=[int(r.split("-")[-1]) for r in ref["根拠"] if ref["判断"] == "a"])
            else:
                an = Q.answer(L, rows, q)
                got = dict(答え=an["表からの回答"], 開いた=an["開いた"])
            th = C.things(got["答え"])
            mixed, missed = sorted(set(th) - set(right)), sorted(set(right) - set(th))
            sc = E.score(got["開いた"], need, [])
            ok = not mixed and not missed and not sc["余分"] and not sc["取りこぼし"]
            one["問い"][name] = dict(欄=None if q is None else q["欄"], 先=None if q is None else q["値"]["先"], **got,
                                   混入=mixed, 取りこぼし=missed, 開くべき=need, 参照の成功=sorted(set(need) & set(got["開いた"])), 余分=sc["余分"], 一致=ok)
            t["問い"] += 1
            t["一致"] += ok
            t["混入"] += bool(mixed)
            t["取りこぼし"] += bool(missed)
            t["開いた総数"] += len(got["開いた"])
            t["開くべき"] += len(need)
            t["参照の成功"] += len(set(need) & set(got["開いた"]))
            t["余分"] += len(sc["余分"])
            if name in prev_ok and prev_ok[name] and not ok:
                t["退行"] += 1
            prev_ok.setdefault(name, ok)
        one["合計"] = t
        res["組"][arm] = one
    res["規則が働いた問い"] = dict(規則3_問い=q3)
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
    w(dict(規則が働いた行=res["規則が働いた行"], 規則が働いた問い=res["規則が働いた問い"]))
    for arm, v in res["組"].items():
        w(dict(組=arm, 行=v["行"], 件数=v["件数"], 保留の欄=v["保留の欄"]))
        for name, y in v["問い"].items():
            w(dict(組=arm, 問い=name, **{k: y[k] for k in ("欄", "先", "答え", "開いた", "混入", "取りこぼし", "参照の成功", "余分", "一致")}))
        w(dict(組=arm, 合計=v["合計"]))


if __name__ == "__main__":
    main()
