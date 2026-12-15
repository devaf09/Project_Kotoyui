"""問いの文から 日・先・尋ねる欄 を取る読み（研究担当 #1197、464 節の次の候補（1）、測る側の claude、開発用、1 回）。

  python tools/kotoyui_ask_question_read_run.py --out 出力.json

部品（既定の読み v0.2、所在の記録の表 v0.2、437 節の put）は変えない。この道具の中に、問いの読み v0 を置く。
材料は測る側が書いた短い文。研究担当 #1197 の未見の 5 文は、伏せの一覧の語を 籠・傘 に替えた「未見の文の語替え」。
問いの読み v0（既定の読みの上に足す。語ごとの特例は置かない）:
  問いか: 述語に mark で付く PART「か」が在るか、文の中に「?」「？」が在る。どちらも無ければ問いでない（記録の文）。
  述語に直に付く PRON を見る。その格助詞が「か」なら有無の問い（値の空欄は 物）。「も」なら問いの位置としない。
    それ以外で、既定の読みがその語を 物 か 先 に入れていれば、その欄が問われた位置。値は空欄にする。
    どの欄にも入っていなければ、物・先・日 のうち読めなかった欄が 1 つだけの時、その欄が問われた位置。
  述語が取れない（根が PRON など）時は、問いではあるが欄が取れない（保留）。
表からの回答: 有効な行のうち、問いの読めた欄（物・先・日）が全部合う行の、問われた欄の値（先は入れ物）。有無は、合う行が在れば 有り と物。
  合う行が無い時は「表に無い」（無い、とは言わない）。
内部で開く行: 表に入らなかった行のうち、足りない欄が問われた欄（有無なら 物）だけで、読めた欄が問いと合う行（463 節の入口 v0 の一般化）。
問いの渡し方は 3 つ: 手（期待の欄を手で渡す）、問いの読み v0、既定のまま（463 節の q_from_reading）。
実際の発話（尋ねる文）は作らない。開いた問いの形 {行・欄・読めた欄} までを返す。
手で置いた値: 材料の文、期待（問いか・尋ねる欄・欄の値）、問いの印（か・？）、品詞 PRON、格助詞 か・も の扱い。乱数なし。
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
import kotoyui_ask_entry_run as E  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402

VERSION = "問いの読み v0"
FIELDS = ("物", "先", "日")
TABLE = {"物": "物", "先": "入れ物", "日": "日"}

LEDGER = ["3日に、傘を籠に入れた。", "3日に、何か1つだけ鞄に入れた。", "2日に、何か1つだけ籠に入れた。", "2日に、帽子を鞄に入れた。"]
# (名, 文, 期待)。期待 = None なら問いでない。欄 = 尋ねる欄、値 = 読めるべき欄。
QUESTIONS = [
    ("既出 1", "2日に籠に入れたのは何？", dict(欄="物", 値=dict(物=None, 先="籠", 日=2))),
    ("既出 2", "2日に籠に何を入れた？", dict(欄="物", 値=dict(物=None, 先="籠", 日=2))),
    ("語替え 1 物", "3日に籠に何を入れましたか", dict(欄="物", 値=dict(物=None, 先="籠", 日=3))),
    ("語替え 2 有無", "3日に籠に何か入れましたか", dict(欄="有無", 値=dict(物=None, 先="籠", 日=3))),
    ("語替え 3 否定の報告", "3日に籠に何も入れませんでした", None),
    ("語替え 4 先", "3日に傘をどこに入れましたか", dict(欄="先", 値=dict(物="傘", 先=None, 日=3))),
    ("語替え 5 日", "いつ籠に傘を入れましたか", dict(欄="日", 値=dict(物="傘", 先="籠", 日=None))),
]


def read_q(toks):
    r = LE.read(toks)
    vals = {k: r.get(k) for k in FIELDS}
    root = next((t for t in toks if t[3] == 0), None)
    kids = {}
    for t in toks:
        kids.setdefault(t[3], []).append(t)
    verb = None if root is None else (root if root[2] == "VERB" else next((c for c in kids.get(root[0], []) if c[2] == "VERB" and c[4] == "acl"), None))
    is_q = any(t[2] == "PART" and t[1] == "か" and t[4] == "mark" and verb is not None and t[3] == verb[0] for t in toks) \
        or any(t[2] == "PUNCT" and t[5] in ("?", "？") for t in toks)
    out = dict(問い=is_q, 欄=None, 値=None, 述語=None if verb is None else verb[1], 保留=None)
    if not is_q:
        return out
    if verb is None:
        out["保留"] = "述語が取れない"
        return out
    field = None
    for p in kids.get(verb[0], []):
        if p[2] != "PRON":
            continue
        case = next((c[1] for c in kids.get(p[0], []) if c[4] == "case"), None)
        if case == "か":
            field = "有無"
            break
        if case == "も":
            continue
        hit = [k for k in ("物", "先") if vals[k] == p[5] or vals[k] == p[1]]
        if hit:
            field = hit[0]
            vals[field] = None
            break
        empty = [k for k in FIELDS if vals[k] in (None, "")]
        if len(empty) == 1:
            field = empty[0]
            break
    if field is None:
        out["保留"] = "問われた位置が取れない"
        return out
    out["欄"], out["値"] = field, vals
    return out


def answer(L, rows, q):
    if q is None:
        return dict(表からの回答=None, 開いた=[])
    known = {k: v for k, v in q["値"].items() if v not in (None, "")}
    asked = "物" if q["欄"] == "有無" else q["欄"]
    hit = [x for x in L.table() if x["状態"] == "有効" and all(x[TABLE[k]] == v for k, v in known.items())]
    if q["欄"] == "有無":
        ans = dict(有無="有り", 物=[x["物"] for x in hit]) if hit else "表に無い"
    else:
        ans = [x[TABLE[asked]] for x in hit] or "表に無い"
    opened = [x["行"] for x in rows if x["表"]["結果"] != "記録" and x["表"]["足りない"] == [asked]
              and all(x["読み"].get(k) == v for k, v in known.items())]
    return dict(表からの回答=ans, 開いた=opened)


def baseline(toks):
    q = E.q_from_reading(LE.read(toks))
    return None if q is None else dict(欄=q["欄"], 値=dict(物=None, 先=q["先"], 日=q["日"]))


def judge(got, want):
    if want is None:
        return dict(問いの成立=got is None, 欄が合う=got is None, 値が合う=got is None, 取り違え=False)
    if got is None:
        return dict(問いの成立=False, 欄が合う=False, 値が合う=False, 取り違え=False)
    return dict(問いの成立=True, 欄が合う=got["欄"] == want["欄"], 値が合う=got["値"] == want["値"],
                取り違え=got["欄"] == "物" and want["欄"] != "物")


def run(parse):
    L, rows = E.build([LE.read(parse(s)) for s in LEDGER])
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION, P.VERSION], 表の行=rows, 件数=L.count(), 問い={})
    tot = {}
    for name, s, want in QUESTIONS:
        toks = parse(s)
        qr = read_q(toks)
        arms = dict(手=None if want is None else dict(欄=want["欄"], 値=dict(want["値"])),
                    問いの読み=dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None,
                    既定のまま=baseline(toks))
        hand = answer(L, rows, arms["手"])
        one = dict(文=s, 期待=want, 問いの読みの観測=qr, 渡し方={})
        for arm, q in arms.items():
            a = answer(L, rows, q)
            j = judge(q, want)
            j.update(回答が手と同じ=a["表からの回答"] == hand["表からの回答"], 開いた行が手と同じ=a["開いた"] == hand["開いた"])
            one["渡し方"][arm] = dict(問い=q, **a, 判定=j)
            t = tot.setdefault(arm, dict(問い=0, 問いの成立=0, 欄が合う=0, 値が合う=0, 取り違え=0, 回答が手と同じ=0, 開いた行が手と同じ=0))
            t["問い"] += 1
            for k in j:
                t[k] += bool(j[k])
        res["問い"][name] = one
    res["合計"] = tot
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
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]),
                                          hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    w(dict(表の行=[[x["行"], x["表"]["結果"], x["表"].get("足りない")] for x in res["表の行"]], 件数=res["件数"]))
    for name, v in res["問い"].items():
        w(dict(問い=name, 観測=v["問いの読みの観測"]))
        for arm, y in v["渡し方"].items():
            w(dict(問い=name, 渡し方=arm, 欄=None if y["問い"] is None else y["問い"]["欄"], 表からの回答=y["表からの回答"], 開いた=y["開いた"], 判定=y["判定"]))
    w(dict(合計=res["合計"]))


if __name__ == "__main__":
    main()
