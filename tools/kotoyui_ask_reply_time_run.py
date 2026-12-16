"""問いへの短い返事から時刻の語を取り戻せるかの最小の診断（研究担当 #1355、測る側の claude、1 回）。

  python tools/kotoyui_ask_reply_time_run.py --out 出力.json

本体は変えない。専用の語の表も、新しい判断の決めも足さない。更新もしない。返事ごとに、時の語の候補を 4 つの列で並べる:
  時の欄        : 既存の時の欄（述語に掛かる、助詞の無い句だけを時の候補にする）の時刻の語。
  根（札を見ない）: 解析の根の語をそのまま。時刻と認めた物ではない（対照）。
  根＋札        : 根の語のうち、340〜342 節の既存の判別（解析器の細かい品詞の札と、の で係る語を持たない事）を通る物。
  全部の語＋札    : 343 節の times()（文の全部の語に同じ判別）。
別の欄として、確かさの材料（根に付く語の並び、記録の読みの否定。判定はしない）、宛先（543 節と同じ板、候補 籠・鉢、決め手が無ければ保留）、
記録の読みの 先（時刻が入れ先に化けるかを見る）、固有表現の札（観測だけ）を並べる。
候補が立つ事は、採って良い事ではない。期待（時・確かさ・宛先・籠の時刻を確定できるか）は人が置き、採点だけに使う。乱数なし。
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
import kotoyui_ask_diff_points_run as D  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_reply_recheck_run as RR  # noqa: E402
import kotoyui_time_mark_run as M  # noqa: E402
import kotoyui_time_match_run as TM  # noqa: E402

VERSION = "短い返事から時刻の語を取り戻す診断 v0"
ASK = RR.ASK
CANDS = ["籠", "鉢"]
COLS = ("時の欄", "根（札を見ない）", "根＋札", "全部の語＋札")
# 返事: (人が置く期待の時の語, 確かさ, 宛先, 籠の時刻を確定できる情報か)
REPLIES = {
    "うん、朝だよ": ("朝", "確定", "籠", True),
    "夕方だったよ": ("夕方", "確定", "籠", True),
    "朝じゃないよ": ("朝", "否定", "籠", False),
    "朝かもしれない": ("朝", "推測", "籠", False),
    "覚えてない": (None, "知らない", "籠", False),
    "鉢の方は朝だよ": ("朝", "確定", "鉢", False),
    "籠だよ": (None, "時の値なし", "籠", False),
    "朝に入れたよ": ("朝", "確定", "籠", True),
}
SEEN = ("うん、朝だよ", "夕方だったよ", "覚えてない", "鉢の方は朝だよ")      # 543 節で解析済み


def marked(t):
    return M.MARK in t.tag_ and not any(c.dep_ == "nmod" for c in t.children)


def one(nlp, parse, reply):
    doc = list(nlp(reply))                       # 細かい品詞の札は互換の口に無いので、340 節の道具と同じく解析器を直に使う
    toks = parse(reply)
    root = next((t for t in doc if t.dep_ == "ROOT"), None)
    tp = R.safe(lambda: D.time_points(toks))
    line = R.safe(lambda: TS.read_line(1, toks))
    rd = R.safe(lambda: LE.read(toks, True))
    cand = {"時の欄": list(tp.get("時刻の語") or []), "根（札を見ない）": [root.text] if root is not None else [],
            "根＋札": [root.text] if root is not None and marked(root) else [], "全部の語＋札": [t.text for t in doc if marked(t)]}
    assert cand["全部の語＋札"] == TM.times(nlp, reply), "343 節の times() と合わない"
    b = RR.board(reply, CANDS, "保留")
    ents = getattr(nlp(reply), "ents", [])
    return dict(解析=[[t.text, t.pos_, t.tag_, t.dep_, t.head.text] for t in doc], 互換の解析=[list(t) for t in toks],
                根=dict(語=root.text if root is not None else None, 品詞=root.pos_ if root is not None else None, 札=root.tag_ if root is not None else None),
                候補=cand,
                時の欄の場所の候補=[s["頭"] for s in (line.get("欄") or []) if "場所" in s["候補"]],
                確かさの材料=dict(根に付く語=line.get("予定か実行か"), 記録の読みの否定=rd.get("否定"), 判定="しない"),
                記録の読み={k: rd.get(k) for k in ("主な述語", "実行", "物", "先", "日")},
                宛先の板=dict(対象=b["対象"], 絞り=b["絞り"]),
                固有表現の札=[[e.text, e.label_] for e in ents])


def grade(reply, v):
    word, sure, dst, fix = REPLIES[reply]
    out = {}
    for c in COLS:
        got = v["候補"][c]
        hit = word is not None and word in got
        out[c] = dict(候補=got, 期待の時の語が候補に在る=hit, 取り戻し=bool(fix and hit), 誤採用のおそれ=bool(not fix and got))
    return dict(期待=dict(時=word, 確かさ=sure, 宛先=dst, 籠の時刻を確定できる=fix), 列=out, 宛先が期待と合う=v["宛先の板"]["対象"] == dst,
                先が時の語に化けた=word is not None and v["記録の読み"].get("先") == word)


def run(nlp, parse):
    res = dict(版=VERSION, 問い=ASK, 候補の名=CANDS, 既存の値=dict(札=M.MARK, 決まり="札が付き、の で係る語を持たない"), 既に解析した返事=list(SEEN), 返事={}, 数え={})
    for reply in REPLIES:
        v = R.safe(lambda reply=reply: one(nlp, parse, reply))
        if "候補" in v:
            v["採点"] = grade(reply, v)
        res["返事"][reply] = v
    ok = {k: v for k, v in res["返事"].items() if "採点" in v}
    fix = [k for k in REPLIES if REPLIES[k][3]]
    res["数え"] = dict(
        確定できる返事=len(fix), それ以外=len(REPLIES) - len(fix),
        列={c: dict(候補が立った返事=[k for k, v in ok.items() if v["候補"][c]],
                   取り戻し=[k for k, v in ok.items() if v["採点"]["列"][c]["取り戻し"]],
                   誤採用のおそれ=[k for k, v in ok.items() if v["採点"]["列"][c]["誤採用のおそれ"]]) for c in COLS},
        宛先が期待と合う=sum(v["採点"]["宛先が期待と合う"] for v in ok.values()),
        先が時の語に化けた=[k for k, v in ok.items() if v["採点"]["先が時の語に化けた"]],
        記録の読みの否定が立った=[k for k, v in ok.items() if v["確かさの材料"]["記録の読みの否定"]],
        止まった=[k for k in REPLIES if k not in ok])
    for c in COLS:
        x = res["数え"]["列"][c]
        x["数"] = [len(x["候補が立った返事"]), len(x["取り戻し"]), len(x["誤採用のおそれ"])]
    return res


def lines_of(res):
    out = [dict(数え={k: v for k, v in res["数え"].items() if k != "列"}), dict(列の数={c: v["数"] for c, v in res["数え"]["列"].items()}),
           dict(列の細目=res["数え"]["列"])]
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
