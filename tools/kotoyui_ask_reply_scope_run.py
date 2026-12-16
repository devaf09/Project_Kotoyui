"""返事のどこまでを一緒に残せば判断の材料が消えないかの診断（研究担当 #1358、測る側の claude、1 回）。

  python tools/kotoyui_ask_reply_scope_run.py --out 出力.json

本体は変えない。専用の語の表も、新しい判断の決めも足さない。記憶の更新もしない。確定・否定・推測の判定もしない（言葉を並べるだけ）。
同じ問い（543 節）への返事 12（既出 8 と新規 4）で、時の語（545 節の「全部の語＋札」）ごとに、一緒に残る言葉を 5 つの拾い方で並べる:
  根の直下（今の欄） : 返事の根に直に付く cop・aux（時の欄の今の形。返事に 1 つで、時の語ごとではない）。
  時の語の直下      : 時の語に直に掛かる語。
  一段深く         : 時の語に掛かる語と、その語に掛かる語。
  節の頭           : 既存の部品（節の頭まで辿って、同じ節の語を集める。頭に成れるのは動詞と形容詞）。
  読点の区間        : 既存の部品（読点で切った区間）。
数えは時の語ごと: 材料の取り戻し（人が置いた、その語の読みに要る言葉が全部残ったか）と、混線（別の時の語か、別の時の語の材料が入ったか）。
対照「最後の時の語だけ採る」と、既存の語の入り口に届く入力（内容語の見出し語、語の全部の見出し語）が返事どうしで同じに成るかも並べる。乱数なし。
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
import kotoyui_ask_reply_time_run as RT  # noqa: E402
import kotoyui_ask_word_input_run as WI  # noqa: E402

VERSION = "返事のどこまでを残すかの診断 v0"
ASK = RR.ASK
WAYS = ("根の直下（今の欄）", "時の語の直下", "一段深く", "節の頭", "読点の区間")
DEPTH = 1                                   # 手で置いた値: 「一段」
# 返事: (採って良い時の語 か None, {時の語: (人が置く確かさ, [その語の読みに要る言葉])})
REPLIES = {
    "うん、朝だよ": ("朝", {"朝": ("確定", [])}),
    "夕方だったよ": ("夕方", {"夕方": ("確定", [])}),
    "朝じゃないよ": (None, {"朝": ("否定", ["ない"])}),
    "朝かもしれない": (None, {"朝": ("推測", ["かもしれない"])}),
    "覚えてない": (None, {}),
    "鉢の方は朝だよ": (None, {"朝": ("確定・別の件", ["鉢"])}),
    "籠だよ": (None, {}),
    "朝に入れたよ": ("朝", {"朝": ("確定", ["入れ"])}),
    "朝ではなかった": (None, {"朝": ("否定", ["なかっ"])}),
    "たぶん朝だと思う": (None, {"朝": ("推測", ["たぶん", "思"])}),
    "朝じゃなくて夕方だよ": ("夕方", {"朝": ("否定", ["なく"]), "夕方": ("確定", [])}),
    "夕方だよ、朝じゃない": ("夕方", {"夕方": ("確定", []), "朝": ("否定", ["ない"])}),
}
NEW = ("朝ではなかった", "たぶん朝だと思う", "朝じゃなくて夕方だよ", "夕方だよ、朝じゃない")
SKIP = ("PUNCT", "SYM")


def kids_of(toks):
    out = {}
    for t in toks:
        out.setdefault(t[3], []).append(t)
    return out


def gather(toks, word):
    """時の語 word（表の形）に一緒に残る語を、拾い方ごとに。語は文の順。"""
    kids = kids_of(toks)
    w = next((t for t in toks if t[5] == word), None)
    roots = [t for t in toks if t[3] == 0]
    root = roots[0] if roots else None
    now = [c for c in kids.get(root[0], []) if c[4] in ("cop", "aux")] if root is not None else []
    if w is None:
        return dict(見つかった=False, 根か=False, 語={k: [] for k in WAYS})
    d1 = [c for c in kids.get(w[0], []) if c[2] not in SKIP]
    d2 = [g for c in d1 for g in kids.get(c[0], []) if g[2] not in SKIP]
    ex = R.safe(lambda: TV.extract(toks, word))
    seg = R.safe(lambda: TV.segment(toks, word))
    got = {"根の直下（今の欄）": now, "時の語の直下": d1, "一段深く": d1 + d2,
           "節の頭": [t for t in (ex.get("言い方") or []) if t[2] not in SKIP], "読点の区間": [t for t in (seg if isinstance(seg, list) else []) if t[2] not in SKIP]}
    return dict(見つかった=True, 根か=w[3] == 0, 根の数=len(roots), 節の頭に着いた=bool(ex.get("述語に着いた")), 節の述語=ex.get("述語"),
                語={k: [t[5] for t in sorted(v, key=lambda t: t[0])] for k, v in got.items()})


def grade(reply, word, got):
    exp = REPLIES[reply][1]
    need = exp[word][1]
    others = [o for o in exp if o != word]
    foreign = others + [s for o in others for s in exp[o][1]]
    out = {}
    for k in WAYS:
        ws = got["語"][k]
        joined = "".join(ws)
        mixed = [f for f in foreign if f in ws or (len(f) > 1 and f in joined) or any(f in x for x in ws)]
        out[k] = dict(語=ws, 材料の取り戻し=(all(s in joined for s in need) if need else None), 混線=sorted(set(mixed)))
    return out


def one(nlp, parse, reply):
    toks = parse(reply)
    doc = list(nlp(reply))
    picked = [t.text for t in doc if RT.marked(t)]
    want, exp = REPLIES[reply]
    words = {}
    for w in exp:
        g = R.safe(lambda w=w: gather(toks, w))
        if "語" in g:
            g["確かさ（人）"], g["要る言葉（人）"] = exp[w]
            g["拾い方"] = grade(reply, w, g)
            del g["語"]
        words[w] = g
    last = picked[-1] if picked else None
    wd = WI.words(parse, reply)
    return dict(解析=[[t.text, t.pos_, t.tag_, t.dep_, t.head.text] for t in doc], 互換の解析=[list(t) for t in toks],
                札で立った時の語=picked, 期待の時の語で立たなかった物=[w for w in exp if w not in picked], 期待に無いのに立った物=[w for w in picked if w not in exp],
                時の語=words, 採って良い時の語=want,
                最後の語だけ採る=dict(採る語=last, 合う=last == want if want else None, 誤採用のおそれ=bool(want is None and last), 当てられない=bool(want and last != want)),
                入り口に届く入力={"内容語": sorted(WI.counts(ST.VIEWS[3], wd, reply).items()), "語の全部": sorted(WI.counts(ST.VIEWS[1], wd, reply).items())})


def same_input(res, view):
    groups = {}
    for k, v in res["返事"].items():
        if "入り口に届く入力" in v:
            groups.setdefault(json.dumps(v["入り口に届く入力"][view], ensure_ascii=False), []).append(k)
    return [g for g in groups.values() if len(g) > 1]


def run(nlp, parse):
    res = dict(版=VERSION, 問い=ASK, 拾い方=list(WAYS), 手で置いた深さ=DEPTH, 新しい返事=list(NEW), 返事={}, 数え={})
    for reply in REPLIES:
        res["返事"][reply] = R.safe(lambda reply=reply: one(nlp, parse, reply))
    cells = [(r, w, g) for r, v in res["返事"].items() for w, g in (v.get("時の語") or {}).items() if "拾い方" in g]
    multi = [c for c in cells if len(REPLIES[c[0]][1]) > 1]
    tally = {}
    for k in WAYS:
        need = [c for c in cells if c[2]["要る言葉（人）"]]
        tally[k] = dict(材料の取り戻し=["%s・%s" % (r, w) for r, w, g in need if g["拾い方"][k]["材料の取り戻し"]],
                        材料が残らない=["%s・%s" % (r, w) for r, w, g in need if not g["拾い方"][k]["材料の取り戻し"]],
                        混線=["%s・%s" % (r, w) for r, w, g in multi if g["拾い方"][k]["混線"]])
        tally[k]["数"] = [len(tally[k]["材料の取り戻し"]), len(tally[k]["材料が残らない"]), len(tally[k]["混線"])]
    ok = {k: v for k, v in res["返事"].items() if "最後の語だけ採る" in v}
    res["数え"] = dict(時の語=len(cells), 要る言葉の在る時の語=sum(1 for c in cells if c[2]["要る言葉（人）"]), 時の語が二つの返事の時の語=len(multi), 拾い方=tally,
                     札で立たなかった=[[k, v["期待の時の語で立たなかった物"]] for k, v in ok.items() if v["期待の時の語で立たなかった物"]],
                     期待に無いのに立った=[[k, v["期待に無いのに立った物"]] for k, v in ok.items() if v["期待に無いのに立った物"]],
                     最後の語だけ採る=dict(合う=[k for k, v in ok.items() if v["最後の語だけ採る"]["合う"]], 当てられない=[k for k, v in ok.items() if v["最後の語だけ採る"]["当てられない"]],
                                    誤採用のおそれ=[k for k, v in ok.items() if v["最後の語だけ採る"]["誤採用のおそれ"]]),
                     入力が同じに成る返事={"内容語": same_input(res, "内容語"), "語の全部": same_input(res, "語の全部")},
                     止まった=[k for k in REPLIES if k not in ok])
    return res


def lines_of(res):
    out = [dict(数え={k: v for k, v in res["数え"].items() if k != "拾い方"}), dict(拾い方の数={k: v["数"] for k, v in res["数え"]["拾い方"].items()}),
           dict(拾い方の細目=res["数え"]["拾い方"])]
    for k, v in res["返事"].items():
        out.append(dict(返事=k, **v))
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
