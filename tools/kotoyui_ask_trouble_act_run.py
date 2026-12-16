"""取り出した解き方を既に在る口に渡した時に、実際の動作（内部で開く行）が変わるかの診断（研究担当 #1380 の（ア）、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_act_run.py --out 出力.json

本体は変えない。新しい判断の決めも口も足さない。学習も保存もしない。乱数なし。発話（尋ねる文）は作らない。
動作 = 465 節の表から引く口（answer）に 欄＝欠けた点 を渡した時に開く保留の行。渡せる点は 物・先・日 だけ。
  時刻は、渡す先の口が無い（未接続）。違いを確かめる・分からないと言う・口の答えを止める、も口が無い（未接続）。
人の手の繋ぎは 1 つ: 解き方の語「その点を聞く」→「照らしで 記録に欠け と出た点を、欄として口に渡す」。
比べる 5 つ（同じ問い、同じ口）:
  経験なし      : 今の口のまま（有無の問いを渡すだけ）。
  規則・欠け    : 欠けの点が在れば必ず渡す（経験を使わない対照）。
  規則・印      : 新の決めで印 A が立った時だけ渡す（543 節の案。経験を使わない対照）。
  経験あり      : 552 節の取り出し（分離・形だけ・直接）で「その点を聞く」が 1 つに決まった時だけ渡す。同点は何もしない。
  人が選ぶ      : 人が置いた期待の解き方が「その点を聞く」の時だけ渡す（人が出口を選んだ場合。上の 4 つと分けて読む）。
並べるだけ（主にしない）: 経験ありを 結合・直接、分離・波、結合・波 でも出す。
問いは 552 節の 13 と、1 つ足す: 揃った行と物の欠けた行の 2 行に名指しの問い（期待: そのまま答える。聞かなくて良い時に止まるかを見る）。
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
import kotoyui_ask_answer_check3_run as AC3  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_question_read_run as QR  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_trouble_recall_run as TR  # noqa: E402

VERSION = "取り出した解き方を口に渡す診断 v2"  # v2: 残した形を直に受ける入口 kept を足す（559 節）。v1: 経験の組を引数で受ける。経験の読みの細目を出力に足す（判断は v0 と同じ）
ASKING = "その点を聞く"
PASSABLE = ("物", "先", "日")
MAIN = ("分離", "直接")
SIDE_VIEWS = (("結合", "直接"), ("分離", "波"), ("結合", "波"))
CUE = "形だけ"
ARMS = ("経験なし", "規則・欠け", "規則・印", "経験あり", "人が選ぶ")
EXTRA = {"揃った行と物の欠けた行": ([TR.REC_FULL, TR.REC_NO_THING], TR.ASK_NAMED, "そのまま答える", "有"),
         # 557 節で足す経験の作り（研究担当 #1384 の例。記録にも問いにも時刻が無い。問いには使わない）
         "時刻の無い物の欠け": (["{d}日、{k}に入れた。"], "{d}日、{t}を{k}に入れましたか？", "その点を聞く", "不明")}
MAKE = dict(TR.MAKE, **EXTRA)
ASKS = dict(TR.ASKS, **{"分かれ目 C・揃った行と物の欠けた行": (TR.C, "揃った行と物の欠けた行")})
# 人が置く期待の動作: 開くべき点（渡せる点だけ）と、聞くべきだが口が無い点。
WANT = {"欠け": ([], ["時刻"]), "物が欠け": (["物"], []), "欠けの違う二行": (["物"], ["時刻"]), "先が欠け": (["先"], [])}


def scene(c, kind):
    recs, ask, how, want = MAKE[kind]
    named = "{t}" in ask
    return dict(名="%s・%s" % (c["t"], kind), 場面の文=[r.format(**c) for r in recs], 問いの文=ask.format(**c), 値=(c["t"] if named else None, c["k"], c["d"]), 期待=want), how


def gaps(v):
    x = v["口"][TR.MOUTH][TR.MODE]["照らした行"]
    return [[c["行"], p] for c in x for p, s in c["点"].items() if s == "記録に欠け"]


def passing(req, point):
    """欠けた点を欄にした問い（その点の値は空欄。他は問いの値のまま）。"""
    vals = {k: req.get(k) for k in PASSABLE}
    vals[point] = None
    return dict(欄=point, 値=vals)


def act(L, rows, req, points, do):
    """do が真の時だけ、渡せる点を 1 つずつ口に渡す。→ 開いた行、渡した点、口が無い点。"""
    if not do:
        return dict(渡した点=[], 開いた=[], 口が無い点=[])
    ok = sorted({p for _, p in points if p in PASSABLE})
    no = sorted({p for _, p in points if p not in PASSABLE})
    opened = []
    for p in ok:
        a = QR.answer(L, rows, passing(req, p))
        opened += [[p, i] for i in a["開いた"]]
    return dict(渡した点=ok, 開いた=opened, 口が無い点=no)


def grade(kind, how, a):
    want_open, want_no = WANT.get(kind, ([], []))
    got = sorted({p for p, _ in a["開いた"]})
    return dict(開くべき点=want_open, 開いた点=got, 開くべきで開いた=[p for p in got if p in want_open], 開くべきで開かない=[p for p in want_open if p not in got],
                開かなくて良いのに開いた=[p for p in got if p not in want_open], 聞くべきだが口が無い=want_no)


def detail(b):
    """経験の読みの細目（どこで見込みと違ったかを後から辿る為）。"""
    if "v" not in b:
        return dict(形=b["形"], 解き方=b["how"], 中身=b["中身"], 残した物=True) if "形" in b else dict(止まった=b.get("止まった"))
    v, x = b["v"], b["v"]["口"][TR.MOUTH]
    return dict(形=b["形"], 絞った形={f: TR.shape_of(v, f, True) for f in ("結合", "分離")}, 解き方=b["how"], 場面の文=b["it"]["場面の文"], 問いの文=b["it"]["問いの文"], 要求=v["要求"], 行=v["行"], 口の答え=x["答え"], 口の側=x["側"],
                印=x[TR.MODE]["決めごと"][TR.RULE]["印"], 欠けの点=gaps(v), 照らした行の点=[[c["行"], c["結果"], c["点"]] for c in x[TR.MODE]["照らした行"]], 中身=b["中身"])


def run(parse, taught=None, kept=None):
    """taught = {経験の名: (中身, 作り) か (中身, 作り, 教える解き方)}。無ければ 552 節の 4 つ（557 節の差し替えで使う）。"""
    taught = dict(TR.TAUGHT) if taught is None else taught
    kept = kept or {}   # {経験の名: dict(形={書き方: 項目}, 中身=[...], how=解き方)}。文からではなく、残した形をそのまま使う
    res = dict(版=VERSION, 主の見方="%s・%s・%s" % (MAIN[0], CUE, MAIN[1]), 並べる見方=["%s・%s・%s" % (f, CUE, o) for f, o in SIDE_VIEWS], 比べる物=list(ARMS), 経験={}, 問い={}, 数え={})
    base = {}
    for name, spec in list(taught.items()) + list(ASKS.items()):
        c, kind = spec[0], spec[1]
        it, how = scene(c, kind)
        how = spec[2] if len(spec) > 2 else how
        v = R.safe(lambda it=it: AC3.one(parse, it))
        if "口" not in v:
            base[name] = dict(止まった=v.get("止まった"))
            continue
        base[name] = dict(v=v, it=it, how=how, kind=kind, 形={f: TR.shape_of(v, f) for f in ("結合", "分離")}, 中身=TR.content_of(v))
    for name, k in kept.items():
        base[name] = dict(形=k["形"], 中身=list(k.get("中身") or []), how=k["how"], 残した物=True)
    taught = dict(taught, **{n: None for n in kept})
    stopped = [n for n, b in base.items() if "形" not in b]
    res["経験"] = {n: detail(base[n]) for n in taught}
    if stopped:
        res["数え"] = dict(止まった=stopped)
        return res
    for name in ASKS:
        b = base[name]
        v, it = b["v"], b["it"]
        x = v["口"][TR.MOUTH]
        L, rows = T.build(parse, it["場面の文"], True)
        req = v["要求"]
        pts = gaps(v)
        mark = x[TR.MODE]["決めごと"][TR.RULE]["印"]
        rec = {}
        for f, o in (MAIN,) + SIDE_VIEWS:
            mem = {n: (TR.cue(base[n]["形"][f], base[n]["中身"], CUE), base[n]["how"]) for n in taught}
            rec["%s・%s" % (f, o)] = TR.recall(TR.cue(b["形"][f], b["中身"], CUE), mem, o)
        main = rec["%s・%s" % MAIN]
        does = {"経験なし": False, "規則・欠け": bool(pts), "規則・印": "A" in mark, "経験あり": main["取り出した解き方"] == ASKING, "人が選ぶ": b["how"] == ASKING}
        for f, o in SIDE_VIEWS:
            does["経験あり（%s・%s）" % (f, o)] = rec["%s・%s" % (f, o)]["取り出した解き方"] == ASKING
        plain = QR.answer(L, rows, dict(欄="有無", 値={k: req.get(k) for k in PASSABLE}))
        arms = {}
        for arm, do in does.items():
            a = act(L, rows, req, pts, do)
            arms[arm] = dict(渡すか=do, **a, 判定=grade(b["kind"], b["how"], a))
        res["問い"][name] = dict(場面の文=it["場面の文"], 問いの文=it["問いの文"], 解析=dict(記録=[[list(t) for t in parse(s)] for s in it["場面の文"]], 問い=[list(t) for t in parse(it["問いの文"])]),
                               行=v["行"], 表の行=[dict(行=r["行"], 結果=r["表"]["結果"], 足りない=r["表"].get("足りない"), 読み={k: r["読み"].get(k) for k in PASSABLE}) for r in rows],
                               口の答え=x["答え"], 口の側=x["側"], 印=mark, 欠けの点=pts, 形=b["形"], 人が置いた解き方=b["how"],
                               取り出し={k: dict(解き方=r["取り出した解き方"], 同点で割れた=r["同点で割れた"], 一番近い=r["一番近い"], 近い順=r["近い順"]) for k, r in rec.items()},
                               今の口のままで開いた行=plain["開いた"], 口の答えは動作で変わらない=True, 比べる物=arms)
    tally = {}
    for arm in list(ARMS) + ["経験あり（%s・%s）" % v_ for v_ in SIDE_VIEWS]:
        g = {n: q["比べる物"][arm]["判定"] for n, q in res["問い"].items()}
        tally[arm] = dict(渡した問い=[n for n, q in res["問い"].items() if q["比べる物"][arm]["渡すか"]],
                          開いた行の数=sum(len(q["比べる物"][arm]["開いた"]) for q in res["問い"].values()),
                          開くべきで開いた=[[n, j["開くべきで開いた"]] for n, j in g.items() if j["開くべきで開いた"]],
                          開くべきで開かない=[[n, j["開くべきで開かない"]] for n, j in g.items() if j["開くべきで開かない"]],
                          開かなくて良いのに開いた=[[n, j["開かなくて良いのに開いた"]] for n, j in g.items() if j["開かなくて良いのに開いた"]],
                          聞くと決めたが口が無い=[[n, q["比べる物"][arm]["口が無い点"]] for n, q in res["問い"].items() if q["比べる物"][arm]["口が無い点"]])
    never = [n for n, q in res["問い"].items() if q["人が置いた解き方"] not in (ASKING, "そのまま答える", None)]
    res["数え"] = dict(止まった=[], 比べる物=tally, 未接続の解き方の問い=never, 今の口のままで開いた行の在る問い=[n for n, q in res["問い"].items() if q["今の口のままで開いた行"]],
                     動作が経験なしと違う問い={arm: [n for n, q in res["問い"].items() if q["比べる物"][arm]["開いた"] != q["比べる物"]["経験なし"]["開いた"]] for arm in tally},
                     経験ありと規則で動作が分かれた問い={r: [n for n, q in res["問い"].items() if q["比べる物"]["経験あり"]["開いた"] != q["比べる物"][r]["開いた"]] for r in ("規則・欠け", "規則・印", "人が選ぶ")})
    return res


def lines_of(res):
    c = res["数え"]
    out = [dict(止まった=c.get("止まった"), 主の見方=res["主の見方"])]
    if "比べる物" not in c:
        return out
    out.append(dict(数={arm: dict(渡した問いの数=len(t["渡した問い"]), 開いた行の数=t["開いた行の数"], 開くべきで開いた=len(t["開くべきで開いた"]), 開くべきで開かない=len(t["開くべきで開かない"]),
                                 開かなくて良いのに開いた=len(t["開かなくて良いのに開いた"]), 聞くと決めたが口が無い=len(t["聞くと決めたが口が無い"])) for arm, t in c["比べる物"].items()}))
    out.append({k: c[k] for k in ("動作が経験なしと違う問い", "経験ありと規則で動作が分かれた問い", "未接続の解き方の問い", "今の口のままで開いた行の在る問い")})
    out.append(dict(細目=c["比べる物"]))
    for n, q in res["問い"].items():
        out.append(dict(問い=n, **{k: q[k] for k in ("場面の文", "問いの文", "表の行", "口の答え", "口の側", "印", "欠けの点", "人が置いた解き方", "取り出し", "今の口のままで開いた行")},
                        比べる物={a: dict(渡すか=x["渡すか"], 渡した点=x["渡した点"], 開いた=x["開いた"], 口が無い点=x["口が無い点"]) for a, x in q["比べる物"].items()}))
        out.append(dict(問い=n, 形=q["形"], 行=q["行"], 解析=q["解析"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
