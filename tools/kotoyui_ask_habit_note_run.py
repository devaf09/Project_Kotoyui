"""章の中で品に付いた動作の控えを使うと、習慣の行を問いの品に当てはめる候補がどう変わるかの診断（研究担当 #1440 の (g)、測る側の claude、1 回）。

  python tools/kotoyui_ask_habit_note_run.py --material 材料.json --out 出力.json

本体も恒久の記憶も変えない。乱数なし。波も閾値も使わない。答えは作らない（候補の場所と、明示の場所を別々に並べるだけ）。学習は無い: 効果は全部、下の「人が置いた決め」から来る。
材料は外のファイルから渡す（道具の中に文を持たない）。形: {"冒頭": [文, ...], "問い": 文, "例": {名: 続きの文, ...}, "期待": {名: {"候補": [場所, ...], "明示": [場所, ...]}}（期待は無くても良い）}。
  続きの文は「。」で切り、1 文を 1 行にする。章の行 = 冒頭 ＋ 続きの行。
使う部品（既存のまま）:
  出来事の控え i49zzzzz_event_note.note(行, 文, 解析) : 行ごとの 述語（原形・付いた名詞の句と係り方と助詞）と、動詞が修飾に掛かる名詞（言及）。経路 paths は使わない。
  読み i49_ledger_entry.read(解析の並び)            : 行の 物 と 先（に・へ・から の場所）。問いの品もこれで読む。
人が置いた決め（測る前に固定）:
  習慣の行        = 動詞の修飾が付いた名詞（言及）を持ち、先が読めた行。語（いつも 等）では決めない。
  問いの品の句    = 問いの控えの述語に、係り方 obj（無ければ nsubj）で付いた名詞の句。控えの作り方なので、色などの形容詞は落ちる。
  品に付いた動作  = 問いの品の句と同じ句（文字列の一致。控えの句どうし）の名詞が、係り方 obj で付いた述語の原形。
  当てはめの候補  = 習慣の行の修飾の動詞の原形が、品に付いた動作に在る時、その行の先。確定ではなく候補。
  明示の場所      = 習慣の行でない行で、読みの 物 が問いの読みの 物 と同じ（読みどうし。形容詞つき）で、先が読めた時の先。候補とは別の欄に出し、混ぜない・消さない。
比べる列:
  控えを使う      : 上の通り（問いの品に付いた動作だけ）
  品を見ない（対照）: 章のどの名詞に付いた動作でも使う（係り方 obj の述語の原形の全部）。違いは「品との対応」だけ
取れなかった所は直さず、「取得失敗」に書く。
限界: 控えの句は形容詞を落とすので、同じ名で形容詞だけ違う別の品は、動作の突き合わせでは見分けられない。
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

VERSION = "習慣の当てはめの候補の診断 v1"  # v1: 流す前の直し。動作の突き合わせは控えの句どうしで比べる（読みの物は形容詞を残し、控えの句は落とすので、混ぜると一致しない）
COLS = ("控えを使う", "品を見ない（対照）")
OBJ = "obj"


def split_rows(text):
    return [x.strip() + "。" for x in text.split("。") if x.strip()]


def item_phrase(qnote):
    """問いの控え → 問いの品の句（obj、無ければ nsubj で付いた名詞の句）。"""
    for how in (OBJ, "nsubj"):
        for v in qnote["述語"]:
            for x in v["名詞"]:
                if x["係り方"] == how:
                    return x["句"]
    return None


def habits(notes, reads):
    """習慣の行 = 言及（動詞の修飾が付いた名詞）を持ち、先が読めた行。"""
    out = []
    for n, r in zip(notes, reads):
        if n["言及"] and r.get("先") not in (None, ""):
            out.append(dict(行=n["行"], 先=r["先"], 言及=[dict(句=m["句"], 修飾の原形=[v["原形"] for v in m["修飾"]]) for m in n["言及"]]))
    return out


def actions(notes, item):
    """→ (問いの品に付いた動作, どの品でも付いた動作, 係り方が obj でない付き方)。どれも [行, 原形, 句]。"""
    mine, any_, other = [], [], []
    for n in notes:
        for v in n["述語"]:
            for x in v["名詞"]:
                rec = [n["行"], v["原形"], x["句"]]
                if x["係り方"] != OBJ:
                    if item is not None and x["句"] == item:
                        other.append(rec + [x["係り方"]])
                    continue
                any_.append(rec)
                if item is not None and x["句"] == item:
                    mine.append(rec)
    return mine, any_, other


def candidates(hab, acts):
    verbs = {a[1] for a in acts}
    out = []
    for h in hab:
        hit = sorted({v for m in h["言及"] for v in m["修飾の原形"] if v in verbs})
        if hit:
            out.append(dict(場所=h["先"], 習慣の行=h["行"], 合った動作=hit, 動作の出所の行=sorted({a[0] for a in acts if a[1] in hit})))
    return out


def stated(notes, reads, item, hab):
    """item = 問いの読みの 物（読みどうしで比べる）。"""
    skip = {h["行"] for h in hab}
    return [dict(場所=r["先"], 行=n["行"]) for n, r in zip(notes, reads)
            if n["行"] not in skip and item is not None and r.get("物") == item and r.get("先") not in (None, "")]


def one(notes, reads, item, item_read=None):
    """控えと読みと、問いの品（控えの句・読みの物）→ 1 例の結果。"""
    hab = habits(notes, reads)
    mine, any_, other = actions(notes, item)
    fails = []
    if item is None:
        fails.append("問いの品の控えの句が取れない")
    if item_read is None:
        fails.append("問いの品の読みの物が取れない")
    if not hab:
        fails.append("習慣の行が 1 つも取れない")
    if item is not None and not mine:
        fails.append("問いの品に付いた動作が 1 つも取れない")
    return dict(問いの品の控えの句=item, 問いの品の読みの物=item_read, 習慣の行=hab, 品に付いた動作=mine, どの品でも付いた動作=any_, 目的語でない付き方=other,
                候補={COLS[0]: candidates(hab, mine), COLS[1]: candidates(hab, any_)}, 明示の場所=stated(notes, reads, item_read, hab), 取得失敗=fails)


def places(res, col):
    return sorted({c["場所"] for c in res["候補"][col]})


def run(parse, material):
    import i49_ledger_entry as LE
    import i49zzzzz_event_note as EN
    q = material["問い"]
    qread = LE.read(parse(q))
    qnote = EN.note(0, q, parse)
    item, item_read = item_phrase(qnote), qread.get("物")
    out = dict(版=VERSION, 列=list(COLS), 問いの読み={k: qread.get(k) for k in ("物", "先", "主な述語")}, 問いの控え=qnote, 問いの品の控えの句=item, 問いの品の読みの物=item_read, 例={}, 数え={})
    for name, more in material["例"].items():
        rows = list(material["冒頭"]) + split_rows(more)
        notes = [EN.note(i + 1, x, parse) for i, x in enumerate(rows)]
        reads = [LE.read(parse(x)) for x in rows]
        res = one(notes, [{k: r.get(k) for k in ("物", "先", "元", "実行", "主な述語")} for r in reads], item, item_read)
        want = (material.get("期待") or {}).get(name)
        if want is not None:
            res["期待"] = want
            res["期待と合う"] = {c: places(res, c) == sorted(want.get("候補", [])) for c in COLS}
            res["明示が期待と合う"] = sorted({s["場所"] for s in res["明示の場所"]}) == sorted(want.get("明示", []))
        out["例"][name] = dict(行=rows, 控え=notes, 読み=[{k: r.get(k) for k in ("物", "先", "元", "実行", "主な述語")} for r in reads], **res)
    ex = out["例"]
    out["数え"] = dict(候補の場所={n: {c: places(e, c) for c in COLS} for n, e in ex.items()}, 明示の場所={n: sorted({s["場所"] for s in e["明示の場所"]}) for n, e in ex.items()},
                     列で候補が違う例=[n for n, e in ex.items() if places(e, COLS[0]) != places(e, COLS[1])],
                     期待と合う={n: e.get("期待と合う") for n, e in ex.items()}, 明示が期待と合う={n: e.get("明示が期待と合う") for n, e in ex.items()},
                     取得失敗={n: e["取得失敗"] for n, e in ex.items()}, 習慣の行={n: [h["行"] for h in e["習慣の行"]] for n, e in ex.items()},
                     品に付いた動作={n: e["品に付いた動作"] for n, e in ex.items()})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--material", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    with open(a.material, encoding="utf-8") as f:
        material = json.load(f)
    res = run(KP.make(), material)
    res["材料の sha256"] = hashlib.sha256(open(a.material, "rb").read()).hexdigest()
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    o.write((json.dumps(dict(問いの読み=res["問いの読み"], 問いの品の控えの句=res["問いの品の控えの句"], 数え=res["数え"]), ensure_ascii=False, default=str) + "\n").encode("utf-8"))
    for n, e in res["例"].items():
        o.write((json.dumps(dict(例=n, 習慣の行=e["習慣の行"], 候補=e["候補"], 明示の場所=e["明示の場所"], 目的語でない付き方=e["目的語でない付き方"], 読み=e["読み"]), ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
