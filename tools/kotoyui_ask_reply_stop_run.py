"""別の時の語で辿るのを止めるかどうかの対照（研究担当 #1361、診断だけ、測る側の claude、1 回）。

  python tools/kotoyui_ask_reply_stop_run.py --out 出力.json

本体は変えない。専用の語の表も足さない。判定（確定・否定・推測）もしない。記憶の更新もしない。
拾い方は 548 節の後に出た案: 時の語ごとに「一段深く」と「節の頭」（どちらも 547 節の既存の拾い方）を合わせる。対照は 2 つ:
  切らない: 合わせた物をそのまま。
  切る    : 別の時の語（札で立った語。人が置いた語ではない）と、その下に繋がる語を落とす。自分の下に繋がる語は残す。相手の名も落とす。
材料は、訂正の 4 文（同じ結論の対 2、逆の結論の対 4）と、単独では確定できない 4 文（二択・両方・間・推測）。
数えは別々に出す: 混線と取り戻し（訂正）、関係の言葉と相手の名の取り落とし（後半）、同じ結論の一致と逆の結論の衝突（内容語・語の全部・時の語ごとの材料）、
後半の時の語の材料が、訂正の採って良い時の語の材料と同じに成る数。乱数なし。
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
import i49zzzp_state_text as ST  # noqa: E402
import i49zzzz_target_verb as TV  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_reply_recheck_run as RR  # noqa: E402
import kotoyui_ask_reply_scope_run as RS  # noqa: E402
import kotoyui_ask_reply_time_run as RT  # noqa: E402
import kotoyui_ask_word_input_run as WI  # noqa: E402

VERSION = "別の時の語で止める対照 v0"
ASK = RR.ASK
MODES = ("切らない", "切る")
# 訂正の 4 文: (人が置く結論, {時の語: その語の読みに要る言葉})
FIX = {
    "A 昼じゃなくて夜だよ": ("昼じゃなくて夜だよ", "夜", {"昼": ["なく"], "夜": []}),
    "B 夜だよ、昼じゃない": ("夜だよ、昼じゃない", "夜", {"夜": [], "昼": ["ない"]}),
    "C 夜じゃなくて昼だよ": ("夜じゃなくて昼だよ", "昼", {"夜": ["なく"], "昼": []}),
    "D 昼だよ、夜じゃない": ("昼だよ、夜じゃない", "昼", {"昼": [], "夜": ["ない"]}),
}
SAME = (("A", "B"), ("C", "D"))
OPPOSITE = (("A", "C"), ("A", "D"), ("B", "C"), ("B", "D"))
# 単独では確定できない 4 文: {時の語: (関係の言葉, 相手の名)}
OPEN = {
    "二択 昼か夜だよ": ("昼か夜だよ", {"昼": ("か", "夜"), "夜": ("か", "昼")}),
    "両方 昼も夜も入れたよ": ("昼も夜も入れたよ", {"昼": ("も", "夜"), "夜": ("も", "昼")}),
    "間 昼と夜の間だよ": ("昼と夜の間だよ", {"昼": ("間", "夜"), "夜": ("間", "昼")}),
    "推測 たぶん夜に入れたと思う": ("たぶん夜に入れたと思う", {"夜": ("たぶん", None)}),
}


def subtree(toks, w):
    kids, out, todo = RS.kids_of(toks), set(), [w[0]]
    while todo:
        i = todo.pop()
        if i not in out:
            out.add(i)
            todo += [c[0] for c in kids.get(i, [])]
    return out


def collect(toks, word, others):
    """時の語 word に一緒に残す語（表の形、文の順）を、切らない／切る で。others = 札で立った別の時の語。"""
    w = next((t for t in toks if t[5] == word), None)
    if w is None:
        return dict(見つかった=False, **{m: [] for m in MODES})
    kids = RS.kids_of(toks)
    d1 = [c for c in kids.get(w[0], [])]
    d2 = [g for c in d1 for g in kids.get(c[0], [])]
    ex = R.safe(lambda: TV.extract(toks, word))
    got = {t[0]: t for t in d1 + d2 + list(ex.get("言い方") or []) if t[2] not in RS.SKIP and t[0] != w[0]}
    own = subtree(toks, w)
    bad = set()
    for o in others:
        ot = next((t for t in toks if t[5] == o), None)
        if ot is not None and ot[0] != w[0]:
            sub = subtree(toks, ot)
            bad |= sub if ot[0] in own else sub - own      # 相手が自分の下に在れば相手の下を全部、そうでなければ自分の下を除いて落とす
    order = sorted(got)
    return dict(見つかった=True, 節の頭に着いた=bool(ex.get("述語に着いた")), 切らない=[got[i][5] for i in order], 切る=[got[i][5] for i in order if i not in bad])


def one(nlp, parse, text, words):
    toks = parse(text)
    doc = list(nlp(text))
    picked = [t.text for t in doc if RT.marked(t)]
    wd = WI.words(parse, text)
    out = dict(返事=text, 解析=[[t.text, t.pos_, t.tag_, t.dep_, t.head.text] for t in doc], 互換の解析=[list(t) for t in toks],
               札で立った時の語=picked, 期待の時の語で立たなかった物=[w for w in words if w not in picked], 期待に無いのに立った物=[w for w in picked if w not in words],
               時の語={w: R.safe(lambda w=w: collect(toks, w, [p for p in picked if p != w])) for w in words},
               入力={"内容語": sorted(WI.counts(ST.VIEWS[3], wd, text).items()), "語の全部": sorted(WI.counts(ST.VIEWS[1], wd, text).items())})
    return out


def has(ws, s):
    return s in ws or s in "".join(ws) or any(s in x for x in ws)


def sig(v, mode, only=None):
    """返事の、時の語ごとの材料の並び（比べる単位。表の形のまま、文の順）。only = その時の語だけ。"""
    return json.dumps(sorted([w, g.get(mode)] for w, g in v["時の語"].items() if only in (None, w)), ensure_ascii=False)


def run(nlp, parse):
    res = dict(版=VERSION, 問い=ASK, 対照=list(MODES), 止める決め="別の時の語（札で立った語）と、その下に繋がる語を落とす。自分の下は残す。相手の名も落とす",
               訂正={}, 後半={}, 数え={})
    for name, (text, _, exp) in FIX.items():
        res["訂正"][name] = R.safe(lambda text=text, exp=exp: one(nlp, parse, text, list(exp)))
    for name, (text, exp) in OPEN.items():
        res["後半"][name] = R.safe(lambda text=text, exp=exp: one(nlp, parse, text, list(exp)))
    by = {n[0]: (n, v) for n, v in res["訂正"].items()}
    cnt = dict(止まった=[n for n, v in list(res["訂正"].items()) + list(res["後半"].items()) if "時の語" not in v],
               札で立たなかった=[[n, v["期待の時の語で立たなかった物"]] for n, v in list(res["訂正"].items()) + list(res["後半"].items()) if v.get("期待の時の語で立たなかった物")],
               期待に無いのに立った=[[n, v["期待に無いのに立った物"]] for n, v in list(res["訂正"].items()) + list(res["後半"].items()) if v.get("期待に無いのに立った物")])
    if cnt["止まった"]:
        res["数え"] = cnt
        return res
    for mode in MODES:
        mix, back, lost_rel, lost_name = [], [], [], []
        for name, (text, _, exp) in FIX.items():
            for w, need in exp.items():
                ws = res["訂正"][name]["時の語"][w].get(mode) or []
                foreign = [o for o in exp if o != w] + [s for o in exp if o != w for s in exp[o]]
                if any(has(ws, f) for f in foreign):
                    mix.append("%s・%s" % (name, w))
                if need and all(has(ws, s) for s in need):
                    back.append("%s・%s" % (name, w))
        for name, (text, exp) in OPEN.items():
            for w, (rel, other) in exp.items():
                ws = res["後半"][name]["時の語"][w].get(mode) or []
                if not has(ws, rel):
                    lost_rel.append("%s・%s" % (name, w))
                if other and other not in ws:
                    lost_name.append("%s・%s" % (name, w))
        keep = {(w, json.dumps(v["時の語"][w].get(mode), ensure_ascii=False)) for n, v in res["訂正"].items() for w in [FIX[n][1]]}
        clash = ["%s・%s" % (n, w) for n, v in res["後半"].items() for w, g in v["時の語"].items() if (w, json.dumps(g.get(mode), ensure_ascii=False)) in keep]
        cnt[mode] = dict(訂正の混線=mix, 訂正の否定の側の取り戻し=back, 後半の関係の言葉の取り落とし=lost_rel, 後半の相手の名の取り落とし=lost_name,
                         後半の材料が訂正の採って良い語の材料と同じ=clash,
                         数=dict(混線=len(mix), 取り戻し=len(back), 関係の言葉の取り落とし=len(lost_rel), 相手の名の取り落とし=len(lost_name), 確定と同じ材料=len(clash)))
    views = {"内容語": lambda n: json.dumps(by[n][1]["入力"]["内容語"], ensure_ascii=False), "語の全部": lambda n: json.dumps(by[n][1]["入力"]["語の全部"], ensure_ascii=False)}
    for mode in MODES:
        views["時の語ごとの材料・全部（%s）" % mode] = lambda n, mode=mode: sig(by[n][1], mode)
        views["時の語ごとの材料・採って良い語だけ（%s）" % mode] = lambda n, mode=mode: sig(by[n][1], mode, FIX[by[n][0]][1])
    cnt["対"] = {k: dict(同じ結論で一致=[a + b for a, b in SAME if f(a) == f(b)], 逆の結論で衝突=[a + b for a, b in OPPOSITE if f(a) == f(b)]) for k, f in views.items()}
    for k, v in cnt["対"].items():
        v["数"] = [len(v["同じ結論で一致"]), len(v["逆の結論で衝突"])]
    res["数え"] = cnt
    return res


def lines_of(res):
    c = res["数え"]
    out = [dict(札={k: c.get(k) for k in ("止まった", "札で立たなかった", "期待に無いのに立った")}),
           dict(数={m: c[m]["数"] for m in MODES if m in c}), dict(細目={m: {k: v for k, v in c[m].items() if k != "数"} for m in MODES if m in c}),
           dict(対の数={k: v["数"] for k, v in (c.get("対") or {}).items()}), dict(対の細目=c.get("対"))]
    for part in ("訂正", "後半"):
        for k, v in res[part].items():
            out.append(dict(材料=part, 名=k, **v))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import spacy
    import kotoyui_parser as KP
    res = run(spacy.load("ja_ginza"), KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
