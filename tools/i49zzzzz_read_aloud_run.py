"""読み聞かせの観測 v0.1（責任者 12/09 17:53「小説を読み聞かせた場合、自分の出力（予想）と実際の文章の差から、なにか学べるかな？」）。

新しい機構は足さない。今ある部品（問いの入口 v0.9・出どころの経験 v0.1・小さな認知循環 v0.1 の判断の欄）を、文章を 1 行ずつ読む形につなぐ道具。
採点の鍵は使わない。続きの文そのものを答えにする:
  1 行受ける。その行が「物 X は場所 P に在る」という報告として波に入った時（思考の波の記録で「聞かせた」に成った組）だけ、比べる。
    予想 = その行を受ける前の状態で「X はどこ」を問うた時の判断の欄（回答 / 仮の答え / 保留）。X が初めて出た時は「初出」。
    実際 = その行の言う場所 P。
    当たり = 予想の中身に P が入っている。外れ = 予想は出したが P が入っていない。予想なし = 保留だった。
  その行を受けた後の状態でもう 1 度問うて、割れた保留なら控え、前の控えが決着していれば経験にする（小さな認知循環と同じ順: 決着 → 控え）。
  聞き返しはしない（読み聞かせには答える相手が居ない）。
  「日」= 行を DAY 行ずつに区切った 1 かたまり。日ごとに会話の状態（波）は作り直し、経験と控えだけを持ち越す（小さな認知循環と同じ）。作品をまたいでも経験は持ち越す。
問いの文は雛形 ASK に物の名を入れて作る（題材の語による分岐は無い）。場所の問いとして読めなかった時は、その事を数えて比べない。

  python tools/i49zzzzz_read_aloud_run.py --input <仕様.json> --out <出力.json> [--probe <印の書き出し先>] [--day 行数]
仕様.json = {"作品": {名: [行, 行, ...]}}（行は文字列。「話者「…」」の形なら話者を読む。そうでない行は 1 人の語り手）。
v0.2（研究担当 #657 の方針、12/09）: 予想の採点に「同じ場所の再観測」も入れる。同じ出どころが同じ物・同じ場所をもう 1 度言った行は、
  思考の波では票に数えない（v0.1 のまま。経験に足す独立の根拠も増えない）が、比べには入れて「再観測」の印を付ける。
  --version v0.1 で前の数え方（再観測を比べに入れない）がそのまま出る。既定は v0.1。
出力の「数」には題材の語が入らない。「比べ」の欄は題材の語を含むので、リポジトリや掲示板には出さない。
手で置いた値: 問いの雛形 ASK、1 日の行数 DAY（既定 40）、当たりの決め方（予想の中身を「・」で分けた中に P が有る）。しきい値・係数は無い。乱数なし。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

VERSION = "読み聞かせの観測 v0.1"
VERSION2 = "読み聞かせの観測 v0.2"
SAME = "数えない（同じ出どころ）"
ASK = "%sはどこにある？"
DAY = 40
FIRST, HIT, MISS, NONE, UNREAD = "初出", "当たり", "外れ", "予想なし（保留）", "場所の問いとして読めない"
HEARD = "聞かせた"
LINE_IN, LINE_TIME, LINE_SKIP = "報告として波に入った行", "組の無い行（時間だけ進めた）", "組は有るが数えなかった行"


def _judge(L, talk, exp, item, parse):
    """今の状態で「item はどこ」を問う。→ (入口の回答, 判断の欄) か (None, None)（場所の問いとして読めない時）。"""
    a = L.F.ask(talk, ASK % item, parse)
    if (a["物の場所"] or {}).get("問いの物") != [item] or a["思考の波"] is None:
        return None, None
    return a, L.judge(a, L.E.lean(exp, a), exp)


def read_day(L, mind, lines, parse, again=False):
    """1 日分の行を読む。→ (新しい持ち越し, 比べの記録, 行の内訳)。"""
    F, E, today = L.F, L.E, mind["日"] + 1
    t, exp, rows, known, kinds = F.open_talk(version=F.VERSION9), mind["経験"], [], set(), {}
    for text in lines:
        before = t
        t = F.hear(t, text, parse)
        pairs, did = [], [s["した事"] for s in t["波"]["記録"][-1]["刻み"]]
        k = (LINE_IN if HEARD in did else LINE_TIME if all(d.startswith("時間だけ進めた") for d in did) else LINE_SKIP)
        kinds[k] = kinds.get(k, 0) + 1
        seen = []                                                   # v0.2: 同じ出どころの同じ報告（票には数えない再観測）
        for s in t["波"]["記録"][-1]["刻み"]:
            if s["した事"] == HEARD and tuple(s["組"]) not in pairs:
                pairs.append(tuple(s["組"]))
            elif again and s["した事"] == SAME and tuple(s["組"]) not in seen:
                seen.append(tuple(s["組"]))
        seen = [p for p in seen if p not in pairs]
        for item, place in pairs + seen:
            rec = dict(日=today, 行=len(t["行"]), 物=item, 実際=place)
            if again:
                rec["再観測"] = (item, place) in seen
            if item not in known:
                rec.update(結果=FIRST, 予想の種類=None, 予想=None)
            else:
                a0, j0 = _judge(L, before, exp, item, parse)
                if a0 is None:
                    rec.update(結果=UNREAD, 予想の種類=None, 予想=None)
                elif j0["種類"] == L.HOLD:
                    rec.update(結果=NONE, 予想の種類=L.HOLD, 予想=None, 保留の理由=a0["保留の理由"])
                else:
                    rec.update(結果=HIT if place in str(j0["中身"]).split("・") else MISS, 予想の種類=j0["種類"], 予想=j0["中身"],
                               経験の出典=len(j0["経験の出典"]))
            rows.append(rec)
        for item in dict.fromkeys(p[0] for p in pairs):                 # 受けた後: 決着 → 控え（小さな認知循環と同じ順）
            known.add(item)
            a1, j1 = _judge(L, t, exp, item, parse)
            if a1 is None:
                continue
            done = E.settle(exp, a1)
            done = dict(done, 経験=[e if "日" in e["出典"] else dict(e, 出典=dict(e["出典"], 日=today)) for e in done["経験"]])
            exp = E.note(done, a1)
            for r in rows:
                if r["行"] == len(t["行"]) and r["物"] == item and r["日"] == today:
                    r["後の判断"] = j1["種類"]
    return dict(mind, 日=today, 経験=exp), rows, kinds


def count(rows):
    """→ 題材の語を含まない数。"""
    out = {k: 0 for k in (FIRST, HIT, MISS, NONE, UNREAD)}
    kinds, after, re = {}, {}, {}
    for r in rows:
        out[r["結果"]] += 1
        if r.get("再観測"):
            re[r["結果"]] = re.get(r["結果"], 0) + 1
        if r["結果"] in (HIT, MISS):
            k = r["予想の種類"] + " / " + r["結果"]
            kinds[k] = kinds.get(k, 0) + 1
        if "後の判断" in r:
            after[r["後の判断"]] = after.get(r["後の判断"], 0) + 1
    res = dict(報告=len(rows), 結果=out, 予想の種類ごと=dict(sorted(kinds.items())), 受けた後の判断=dict(sorted(after.items())))
    if any("再観測" in r for r in rows):
        res["うち再観測"] = dict(sorted(re.items()))
    return res


def observe(spec, L, parse, day=DAY, again=False):
    assert set(spec) == {"作品"}, sorted(spec)
    mind, out = L.new(), {}
    for name, lines in spec["作品"].items():
        assert all(isinstance(s, str) for s in lines), name
        rows, kinds = [], {}
        for i in range(0, len(lines), day):
            mind, got, kd = read_day(L, mind, lines[i:i + day], parse, again)
            rows += got
            for k, v in kd.items():
                kinds[k] = kinds.get(k, 0) + v
        ex = mind["経験"]
        out[name] = dict(行=len(lines), 日=-(-len(lines) // day), 行の内訳=dict(sorted(kinds.items())), 数=count(rows), 比べ=rows,
                         経験の数=dict(支持=sum(e["結果"] == "支持" for e in ex["経験"]), 反証=sum(e["結果"] == "反証" for e in ex["経験"]),
                                   出どころ=len({e["出どころ"] for e in ex["経験"]}), 未確認=len(ex["未確認"])))
    return out


def cached(parse):
    memo = {}

    def fn(text, *a, **k):
        key = (text, a, tuple(sorted(k.items())))
        if key not in memo:
            memo[key] = parse(text, *a, **k)
        return memo[key]
    return fn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--probe", help="覗き口の印を書き出す先（別のファイル）")
    ap.add_argument("--day", type=int, default=DAY)
    ap.add_argument("--version", default="v0.1", choices=("v0.1", "v0.2"))
    a = ap.parse_args()
    import i49zzzzz_probe as P
    import i49zzzzz_small_loop as L
    from i49zzzzz_shiori_run import make_parse
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    with P.watch() as marks:
        res = dict(版=[VERSION2 if a.version == "v0.2" else VERSION, L.VERSION, L.F.VERSION9, L.E.VERSION], 一日の行数=a.day,
                   観測=observe(spec, L, cached(make_parse()), a.day, again=a.version == "v0.2"))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    if a.probe:
        with open(a.probe, "w", encoding="utf-8") as f:
            json.dump(dict(版=P.VERSION, 数=P.tally(marks), 印=marks), f, ensure_ascii=False, indent=1, default=str)
    for name, rec in res["観測"].items():
        print(name, "行", rec["行"], json.dumps(rec["行の内訳"], ensure_ascii=False), json.dumps(rec["数"], ensure_ascii=False), json.dumps(rec["経験の数"], ensure_ascii=False))


if __name__ == "__main__":
    main()
