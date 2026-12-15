"""名詞句の先を「の」で繋がる名詞ごと持つ読みを、記録・問いの片側と両方で比べる（研究担当 #1227、476 節の次の候補（1）、測る側の claude、1 回）。

  python tools/kotoyui_ask_np_dst_run.py --out 出力.json

足す規則は 1 つ（規則 3、名詞句をそのまま持つ）: 読みで 先 に入った語が文の中に在り、その語に nmod で係り、格助詞「の」が付く名詞が在れば、
  その名詞の部分木と 先 の語を、文の中の順に繋いで 先 にする（「中」→「鉢の中」）。語ごとの扱いは置かない。
組は 4 つ: 現状／記録だけ（記録の文の読みにだけ規則 3）／問いだけ（問いの読みにだけ規則 3）／両方。
記録の文の読みは両規則あり（469 節）、問いの読みは v0（465 節）、物の問いは 465 節の表からの回答と入口、有無の問いは 473 節の参照の答え方。
材料: 475 節の 4 例（既出）と、測る側が解析器に通す前に固定した対照 3 例（言い換え 2 つ、同じ入れ物の「中」と「下」）。
数える物: 行ごとの 先、問いごとの答え・混入・取りこぼし、開いた行の総数と、開くべき行のうち開いた数（参照の成功）。
  物の問いの根拠は道具が出さないので「未観測」。手で置いた値: 規則 3（品詞の係り方 nmod、格助詞「の」）、対照の材料・正しい物。乱数なし。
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
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402
import kotoyui_ask_record_rules_run as RR  # noqa: E402
import kotoyui_ask_shrink_collision_run as C  # noqa: E402

VERSION = "名詞句の先 v0"
ARMS = {"現状": (False, False), "記録だけ": (True, False), "問いだけ": (False, True), "両方": (True, True)}

EXTRA = {
    "言い換え・記録に中": (["9日に、鉢の中へ本を入れた。"],
                     [("鉢・物", "9日に鉢に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢", 日=9)))],
                     {"鉢・物": (["本"], [])}),
    "言い換え・問いに中": (["9日に、鉢へ本を入れた。"],
                     [("鉢の中・物", "9日に鉢の中に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢の中", 日=9)))],
                     {"鉢の中・物": (["本"], [])}),
    "中と下": (["9日に、鉢の中へ本を入れた。", "9日に、鉢の下へ皿を入れた。"],
             [("鉢の中・物", "9日に鉢の中に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢の中", 日=9))),
              ("鉢の下・物", "9日に鉢の下に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="鉢の下", 日=9)))],
             {"鉢の中・物": (["本"], []), "鉢の下・物": (["皿"], [])}),
}


def np_dst(toks, value):
    """先 の値の語に「の」で係る名詞を繋いだ句。無ければ元の値。"""
    if value in (None, ""):
        return value
    kids = TS._kids(toks)
    head = next((t for t in toks if t[5] == value or t[1] == value), None)
    if head is None:
        return value
    ids = {head[0]}
    for c in kids.get(head[0], []):
        if c[4] == "nmod" and any(g[4] == "case" and g[1] == "の" for g in kids.get(c[0], [])):
            ids |= set(TS._sub(c[0], kids))
    if len(ids) == 1:
        return value
    by = {t[0]: t for t in toks}
    return "".join(by[i][5] for i in sorted(ids) if not (by[i][4] == "case" and by[i][1] != "の" and by[i][3] == head[0]))


def read_rec(toks, rule3):
    r = RR.read_rec(toks, True, True)
    if rule3:
        r["先"] = np_dst(toks, r.get("先"))
    return r


def read_q(toks, rule3):
    qr = Q.read_q(toks)
    if rule3 and qr.get("値") and qr["値"].get("先"):
        qr = dict(qr, 値=dict(qr["値"], 先=np_dst(toks, qr["値"]["先"])))
    return qr


def run_case(parse, lines, qs, truth, r_rec, r_q):
    reads = [read_rec(parse(s), r_rec) for s in lines]
    L, rows = E.build(reads)
    for x, r in zip(rows, reads):
        x["読み"]["否定"] = list(r.get("否定") or [])
    out = dict(行=[[x["行"], x["表"]["結果"], x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows], 問い={})
    for name, s, _want in qs:
        right, need = truth[name]
        qr = read_q(parse(s), r_q)
        q = dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None
        if q is None:
            got = dict(答え=None, 根拠="未観測", 開いた=[])
        elif q["欄"] == "有無":
            ref = X.refer(L, rows, q)
            got = dict(答え=dict(有無=ref["答え"], 物=ref["物"]), 根拠=ref["根拠"],
                       開いた=[int(r.split("-")[-1]) for r in ref["根拠"] if ref["判断"] == "a"])
        else:
            an = Q.answer(L, rows, q)
            got = dict(答え=an["表からの回答"], 根拠="未観測", 開いた=an["開いた"])
        th = C.things(got["答え"])
        out["問い"][name] = dict(先=None if q is None else q["値"]["先"], **got, 混入=sorted(set(th) - set(right)),
                               取りこぼし=sorted(set(right) - set(th)), 開くべき=need, 参照の成功=sorted(set(need) & set(got["開いた"])))
    return out


def run(parse):
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 組={})
    groups = dict(既出=C.CASES, 追加=EXTRA)
    for arm, (r_rec, r_q) in ARMS.items():
        one = dict(例={}, 合計={})
        for g, cases in groups.items():
            t = dict(問い=0, 一致=0, 混入=0, 取りこぼし=0, 開いた総数=0, 開くべき=0, 参照の成功=0)
            for case, (lines, qs, truth) in cases.items():
                v = run_case(parse, lines, qs, truth, r_rec, r_q)
                one["例"][case] = v
                for y in v["問い"].values():
                    t["問い"] += 1
                    t["一致"] += not y["混入"] and not y["取りこぼし"] and sorted(y["開いた"]) == sorted(y["開くべき"])
                    t["混入"] += bool(y["混入"])
                    t["取りこぼし"] += bool(y["取りこぼし"])
                    t["開いた総数"] += len(y["開いた"])
                    t["開くべき"] += len(y["開くべき"])
                    t["参照の成功"] += len(y["参照の成功"])
            one["合計"][g] = t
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
        for case, y in v["例"].items():
            w(dict(組=arm, 例=case, 行=y["行"]))
            for name, z in y["問い"].items():
                w(dict(組=arm, 例=case, 問い=name, **{k: z[k] for k in ("先", "答え", "開いた", "混入", "取りこぼし", "参照の成功")}))
        w(dict(組=arm, 合計=v["合計"]))


if __name__ == "__main__":
    main()
