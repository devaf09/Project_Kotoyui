"""問いの側だけの診断: 質問文の名詞の候補を全部辿り、動詞への到達・先・日・求める情報を別々に数える（研究担当 #1305、測る側の claude、1 回）。

  python tools/kotoyui_ask_question_reach_run.py --out 出力.json

本体は変えない。新しい文型の規則は足さない。使うのは既存の部品だけ:
  掛かる先を辿って節の頭に着く部品（clause_head）、記録の読み（規則 1〜3）、問いの読み v0。
新しいのは繋ぎ方 1 つ: 着いた動詞を根に置き直した部分（その動詞と、そこに掛かる語だけ）を、既存の読みに渡す。
自力: 候補は文の名詞・固有名詞・数の語を全部。正解の名・日・答えの記録では絞らない。
  候補ごとに、着いた頭（動詞か形容詞か無し）と経路。着いた動詞ごとに、置き直した部分の読み（物・先・日）と問いの読み。
  「候補の中に在る」と「一意に決まった」を分ける（着いた動詞の数、名だけで数えた先の候補の数、既存の決まりで読んだ先）。
  「問いか」は文全体の問いの読みのまま（変えない）。到達とは分けて数える。
別枠（手渡し）: 正解の入れ物の名を渡して、既存の拾い方（extract）が着く述語。上限を見る為。
文: 511 節の 16 問、対照の報告の文 1 つ、未見の言い回し 4 つ。
乱数なし。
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
import i49zzzz_target_verb as TV  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402
import kotoyui_ask_question_entry_run as QE  # noqa: E402

VERSION = "問いの側の到達の診断 v0"
CAND = ("NOUN", "PROPN", "NUM")
A, B = QE.A, QE.B
# 名前: (文, 組, 手渡しの入れ物の名)
TEXTS = {k: (v[0], "511 節", v[2][0]) for k, v in QE.ASKS.items()}
TEXTS.update({
    "対照・報告": ("13日に封筒に入れた物は大きかった。", "対照", A),
    "未見 1": ("13日に封筒に入れたのは何ですか？", "未見", A),
    "未見 2": ("封筒には何が入っていますか？", "未見", A),
    "未見 3": ("13日に封筒へ入れた物を教えてください。", "未見", A),
    "未見 4": ("鞄に入れた物は何だった？", "未見", B),
})
PASSED = ("基準", "終わり 1", "終わり 2", "基準・鞄", "日なし", "有無", "有無・？", "有無・鞄")  # 512 節で通った 8 問


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def path_of(toks, t):
    """t から節の頭までの (表の形, 掛かり方) の列と、着いた頭（無ければ None）。"""
    by, seen, cur, out = {x[0]: x for x in toks}, set(), t, []
    while cur is not None and cur[0] not in seen:
        seen.add(cur[0])
        if TV.is_head(cur):
            return out, cur
        out.append([cur[5], cur[4]])
        cur = by.get(cur[3])
    return out, None


def reroot(toks, head):
    """head と、そこに掛かる語だけを残し、head を根に置き直す。"""
    ids = TV.subtree(toks, head)
    return [tuple(t[:3]) + ((0, "root") if t[0] == head[0] else (t[3], t[4])) + tuple(t[5:]) for t in toks if t[0] in ids]


def pick(d, keys):
    return {k: d.get(k) for k in keys}


def one(parse, text, hand_name):
    toks = parse(text)
    full_rec = safe(lambda: pick(N.read_rec(toks, True), ("主な述語", "物", "先", "日")))
    full_q = safe(lambda: pick(N.read_q(toks, True), ("問い", "欄", "値", "述語", "保留")))
    cands, heads = [], {}
    for t in toks:
        if t[2] not in CAND:
            continue
        p, h = path_of(toks, t)
        cands.append(dict(語=t[5], 品詞=t[2], 経路=p, 頭=None if h is None else [h[5], h[1], h[2]]))
        if h is not None:
            heads.setdefault(h[0], (h, []))[1].append(t[5])
    reached = []
    for _, (h, names) in sorted(heads.items()):
        item = dict(頭=[h[5], h[1], h[2]], 着いた候補=names)
        if h[2] == "VERB":
            sub = reroot(toks, h)
            item["置き直した読み"] = safe(lambda sub=sub: pick(N.read_rec(sub, True), ("主な述語", "物", "先", "日")))
            item["置き直した問いの読み"] = safe(lambda sub=sub: pick(N.read_q(sub, True), ("問い", "欄", "述語", "保留")))
        reached.append(item)
    verbs = [x for x in reached if x["頭"][2] == "VERB"]
    dsts = sorted({str(x["置き直した読み"].get("先")) for x in verbs if x["置き直した読み"].get("先") not in (None, "")})
    days = sorted({str(x["置き直した読み"].get("日")) for x in verbs if x["置き直した読み"].get("日") not in (None, "")})
    hand = safe(lambda: pick(TV.extract(toks, hand_name), ("述語", "対象が見つかった", "述語に着いた")))
    return dict(文=text, 解析=[list(t) for t in toks], 文全体の読み=full_rec, 文全体の問いの読み=full_q, 候補=cands, 着いた頭=reached,
                数え=dict(候補の数=len(cands), 動詞に着いた=bool(verbs), 着いた動詞=[x["頭"][1] for x in verbs], 動詞が一意=len(verbs) == 1,
                        名だけで数えた候補=sum(len(x["着いた候補"]) for x in verbs), 先=dsts, 先が一意=len(dsts) == 1, 日=days,
                        問いと見た=bool(full_q.get("問い")), 求める情報=full_q.get("欄")),
                別枠=dict(渡した名=hand_name, **hand))


def run(parse):
    res = dict(版=VERSION, 文={}, 合計={})
    for name, (text, group, hand_name) in TEXTS.items():
        v = one(parse, text, hand_name)
        v["組"] = group
        res["文"][name] = v
    for g in ("511 節・通った 8", "511 節・止まった 8", "対照", "未見"):
        def member(k, v, g=g):
            if v["組"] != "511 節":
                return v["組"] == g
            return g == ("511 節・通った 8" if k in PASSED else "511 節・止まった 8")
        keys = [k for k, v in res["文"].items() if member(k, v)]
        c = [res["文"][k]["数え"] for k in keys]
        res["合計"][g] = dict(文=len(c), 動詞に着いた=sum(x["動詞に着いた"] for x in c), 動詞が一意=sum(x["動詞が一意"] for x in c),
                            先が一意=sum(x["先が一意"] for x in c), 日が取れた=sum(bool(x["日"]) for x in c),
                            問いと見た=sum(x["問いと見た"] for x in c), 求める情報が取れた=sum(x["求める情報"] is not None for x in c),
                            別枠で述語に着いた=sum(bool(res["文"][k]["別枠"].get("述語に着いた")) for k in keys))
    return res


def lines_of(res):
    out = [dict(合計=res["合計"])]
    for name, v in res["文"].items():
        out.append(dict(文の名=name, 数え=v["数え"], 候補=[[c["語"], c["頭"] and c["頭"][0]] for c in v["候補"]], 別枠=v["別枠"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
