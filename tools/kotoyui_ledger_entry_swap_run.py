"""先の場所の語だけを置き換えた写し（研究担当 #1080、測る側の claude、開発用）。部品も入口の規則も変えない。

  python tools/kotoyui_ledger_entry_swap_run.py --out 出力.json --words 語.json

409 節の読み出し（kotoyui_ledger_entry_other_run.run）を 2 回流す。
  元の語  元・先 とも --words の語（410 節と同じ条件）。
  置換    元 は --words の語のまま、先 だけを SWAP_DST に置き換える（測る前に固定した語。結果を見て選び直さない）。
  元も置換  先 は SWAP_DST、元 も SWAP_SRC に置き換える（v0.2、研究担当 #1083。測る前に固定した語）。
出力は、数字表記の文（B1〜B4）と実行の対（P1・P2）、その 4 写し（数字の訂正・数字の移動・完了・未実行）だけ。
どの群でも、元の語は 入れ物E、先の語は 入れ物F と伏せて出す。
手で置いた値: SWAP_DST、SWAP_SRC。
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
import kotoyui_ledger_entry_other_run as R  # noqa: E402

VERSION = "先の語の置き換えの読み出し v0.2"
SWAP_DST = "金庫"
SWAP_SRC = "物置"
KEEP_LINES = ("B1", "B2", "B3", "B4", "P1", "P2")
KEEP_COPIES = ("数字の訂正", "数字の移動", "完了", "未実行")


def run(n, parse):
    out = dict(版=VERSION, 置換の語=SWAP_DST, 群={})
    for g, words in (("元の語", dict(n)), ("置換", dict(n, 先=SWAP_DST)), ("元も置換", dict(n, 元=SWAP_SRC, 先=SWAP_DST))):
        res = R.run(words, parse)
        out["群"][g] = dict(文={k: res["文"][k] for k in KEEP_LINES}, 写し={k: res["写し"][k] for k in KEEP_COPIES})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", required=True, help="{元, 先} の実際の語")
    a = ap.parse_args()
    with open(a.words, encoding="utf-8") as f:
        w = json.load(f)
    n = {"元": w["元"], "先": w["先"]}
    import kotoyui_parser as KP
    res = run(n, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / 置換の語 先 %s・元 %s / 出力 sha256 %s\n" % (VERSION, SWAP_DST, SWAP_SRC, sha)).encode("utf-8"))
    for g, v in res["群"].items():
        for k, x in v["文"].items():
            r = {f: x["読み"][f] for f in ("主な述語", "実行", "物", "元", "先", "日", "日の出所", "日の掛かり先", "ほかの名詞の日")}
            o.write((json.dumps(dict(群=g, 文=k, **r, 自動で合った=x["自動で合った"], 解析=x["解析"]), ensure_ascii=False) + "\n").encode("utf-8"))
        for c, x in v["写し"].items():
            o.write((json.dumps(dict(群=g, 写し=c, 段=x["段"], 件数=x["件数"], 表=x["表"]), ensure_ascii=False) + "\n").encode("utf-8"))
            o.write((json.dumps(dict(群=g, 写し=c, 問い=[(q["問い"], q["期待"], q["得た"], q["一致"], q["根拠"]) for q in x["問い"]]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
