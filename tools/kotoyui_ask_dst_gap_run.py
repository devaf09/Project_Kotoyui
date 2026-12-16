"""入れ先の不足: 保留が立った時、本当に人に尋ねる必要が在るかを見る（研究担当 #1312、測る側の claude、1 回）。

  python tools/kotoyui_ask_dst_gap_run.py --out 出力.json

本体は変えない。品名の判定はしない。文はどれも「13日に」で始め、1 文ずつ独立に表を作る。
残す物（別々に）:
  1. 既存の読みと保留の理由（足りない欄）。
  2. 原文に残った候補: 日でない名詞で、に・へ の付く語を、掛かる先を問わず全部（正解の名は渡さない）。か の付く名詞は別に残す（候補には数えない）。
     これは新しい繋ぎ方（道具の中だけ）。
  3. 再読で回収できた先: 既存の辿り方（節の頭まで辿る）で主な動詞に着いた候補 / 掛かる先を問わない候補。
  4. 質問の候補: 既存の答え方に、入れ先 の要求を渡した時の答えと開いた行。添える値は 2 通り（日だけ / 日と、人が渡す品の名）。
  5. 決め方 2 つの当否（人が置いた期待と比べる）:
     既存だけ = 先が読めたらその値、読めなければ尋ねる。
     素朴な再読 = 先が読めなければ、候補が 1 つならその値、0 なら尋ねる、2 つ以上なら確かめる。
     印: 合う / 不要な質問 / 誤確定 / 見逃し。
  実際の発話を作る部品は無い（0）。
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
import i49_ledger_entry as LE  # noqa: E402
import i49_time_slot as TS  # noqa: E402
import i49zzzz_target_verb as TV  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402

VERSION = "入れ先の不足の診断 v0"
DAY, HEAD = 13, "13日に"
ASK, SETTLE, CONFIRM = "尋ねる", "決める", "確かめる"
# 名前: (文, 組, 人が渡す品の名, 期待の動き, 期待の値)
TEXTS = {
    "A1": (HEAD + "封筒に小さいしおりを入れた。", "A", "小さいしおり", SETTLE, "封筒"),
    "A2": (HEAD + "小さいしおりを封筒に入れた。", "A", "小さいしおり", SETTLE, "封筒"),
    "A3": (HEAD + "小さいしおりを入れた。", "A", "小さいしおり", ASK, None),
    "A4": (HEAD + "封筒に入れた。", "A", None, SETTLE, "封筒"),
    "A5": (HEAD + "封筒か鞄に入れた。", "A", None, CONFIRM, ["封筒", "鞄"]),
    "A5 物あり": (HEAD + "小さいしおりを封筒か鞄に入れた。", "A", "小さいしおり", CONFIRM, ["封筒", "鞄"]),
    "対照": (HEAD + "子どもに小さい靴を入れた。", "対照", "小さい靴", ASK, None),
    "B1": (HEAD + "缶に大きいボタンを入れた。", "B", "大きいボタン", SETTLE, "缶"),
    "B2": (HEAD + "大きいボタンを缶に入れた。", "B", "大きいボタン", SETTLE, "缶"),
    "B3": (HEAD + "大きいボタンを入れた。", "B", "大きいボタン", ASK, None),
    "B4": (HEAD + "缶に入れた。", "B", None, SETTLE, "缶"),
    "B5": (HEAD + "缶か鉢に入れた。", "B", None, CONFIRM, ["缶", "鉢"]),
}


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def nouns(toks):
    """日でない名詞と、その助詞・掛かる先・既存の辿り方で着く頭。"""
    by, kids = {t[0]: t for t in toks}, TS._kids(toks)
    root = next((t for t in toks if t[3] == 0), None)
    out = []
    for t in toks:
        if t[2] not in TV.NOUNS or LE._day(t[0], by, kids) is not None or t[1] == "日":
            continue
        head = TV.clause_head(toks, t)
        up = by.get(t[3])
        out.append(dict(語=t[5], 助詞=LE._case(t, kids), 掛かる先=None if up is None else up[5], 掛かり方=t[4],
                        着いた頭=None if head is None else head[5], 主な動詞に着いた=bool(head is not None and root is not None and head[0] == root[0])))
    return out


def decide(read_dst, cands):
    """→ (既存だけ, 素朴な再読)。それぞれ (動き, 値)。"""
    if read_dst not in (None, ""):
        return (SETTLE, read_dst), (SETTLE, read_dst)
    if len(cands) == 1:
        return (ASK, None), (SETTLE, cands[0])
    return (ASK, None), ((ASK, None) if not cands else (CONFIRM, sorted(cands)))


def mark(got, want_act, want_val):
    act, val = got
    if act == want_act and (act == ASK or val == want_val):
        return "合う"
    if act == SETTLE:
        return "誤確定"
    if act == ASK and want_act == SETTLE:
        return "不要な質問"
    return "見逃し"


def give(L, rows, thing):
    q = dict(欄="先", 値=dict(物=thing, 先=None, 日=DAY))
    an = Q.answer(L, rows, q)
    return dict(答え=an["表からの回答"], 開いた=an["開いた"])


def one(parse, text, thing, want_act, want_val):
    toks = parse(text)
    L, rows = T.build(parse, [text], True)
    r = rows[0] if rows else dict(読み={}, 表={})
    ns = nouns(toks)
    cands = [n["語"] for n in ns if n["助詞"] in ("に", "へ")]
    by_trace = [n["語"] for n in ns if n["助詞"] in ("に", "へ") and n["主な動詞に着いた"]]
    old, naive = decide(r["読み"].get("先"), cands)
    out = dict(文=text, 解析=[list(t) for t in toks], 読み={k: r["読み"].get(k) for k in ("物", "先", "日", "実行")}, 表への入り方=r["表"],
               表の行=[[x["ID"], x["物"], x["入れ物"], x["日"], x["状態"]] for x in L.table()], 名詞=ns,
               原文に残った候補=cands, かの付く名詞=[n["語"] for n in ns if n["助詞"] == "か"],
               再読で回収できた先=dict(既存の辿り方=by_trace, 掛かる先を問わない=cands),
               質問の候補={"日だけ添える": safe(lambda: give(L, rows, None))},
               期待=dict(動き=want_act, 値=want_val),
               決め方={"既存だけ": dict(動き=old[0], 値=old[1], 印=mark(old, want_act, want_val)),
                     "素朴な再読": dict(動き=naive[0], 値=naive[1], 印=mark(naive, want_act, want_val))},
               実際の発話=0)
    if thing is not None:
        out["質問の候補"]["日と品の名を添える"] = safe(lambda: give(L, rows, thing))
    return out


def run(parse):
    res = dict(版=VERSION, 文={}, 合計={})
    for name, (text, group, thing, act, val) in TEXTS.items():
        v = safe(lambda: one(parse, text, thing, act, val))
        v["組"] = group
        res["文"][name] = v
    for rule in ("既存だけ", "素朴な再読"):
        c = {}
        for v in res["文"].values():
            m = v["決め方"][rule]["印"] if "決め方" in v else "止まった"
            c[m] = c.get(m, 0) + 1
        res["合計"][rule] = c
    return res


def lines_of(res):
    out = [dict(合計=res["合計"])]
    for name, v in res["文"].items():
        out.append(dict(文の名=name, **{k: v.get(k) for k in ("読み", "表への入り方", "表の行", "原文に残った候補", "かの付く名詞", "再読で回収できた先",
                                                       "質問の候補", "期待", "決め方", "止まった") if k in v}))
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
