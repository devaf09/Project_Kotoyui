"""言い直しの効きを比べる道具（掲示板 #758 の依頼の形。開発用）。条件ごとに、新しい状態から 3 つを取る。

  python tools/kotoyui_restate_run.py --input 条件.json --out 記録.json [--host 127.0.0.1:11447] [--model gemma4:12b-it-qat] [--reader 場所|出来事]
--reader 出来事 = 研究担当 #762 の指示（出来事の順と、起きた・起きなかった・まだの事を保つ）で言い直させ、形で選ばずに最大 5 行を渡す（316 節）。既定は 場所（313 節と同じ）。
条件.json = {"問い": 文, "条件": {名: [原文の行, ...]}}。正解や期待は入れない（入っていたら止まる）。
  ① 単独    : 原文の行だけを読んだことゆい（BOT の既定の核、切り替えは切）の返事。
  ② 言い直し: 読み手の普段の指示（読み合い v0.1 と同じ文）で、原文の行だけを LLM に言い直させた生の返事。ほかの条件・①の返事・期待は渡さない。
  ③ その後  : 新しい状態のことゆいに、② を読み合い v0.1 と同じ整えで行にして渡し（読み手の名「…」の形）、同じ問いを尋ねた返事。聞き手・確かめ役は使わない。
条件どうしは何も持ち越さない。LLM は温度 0・種 0・think なし。記録には原文と LLM の返事が入る。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_bot as B  # noqa: E402
import kotoyui_yomiai as Y  # noqa: E402
import kotoyui_yomiai_run as R  # noqa: E402


def _ans(r):
    return dict(返事=r["返事"], 種類=r["種類"], 回答=r["回答"], 保留の理由=r["保留の理由"], 根拠=r["根拠"])


READERS = {"場所": (Y.SYS_READ, Y.facts), "出来事": (Y.SYS_READ_EVENTS, Y.events)}


def compare(spec, chat, make_bot, reader="場所"):
    system, take = READERS[reader]
    assert set(spec) == {"問い", "条件"}, sorted(spec)
    out = {}
    for name, lines in spec["条件"].items():
        alone = make_bot()
        for ln in lines:
            alone.say(ln)
        raw = chat(system, "\n".join(lines))
        passed = [f"{Y.READER}「{f}」" for f in take(raw)]
        after = make_bot()
        for ln in passed:
            after.say(ln)
        out[name] = dict(原文=lines, 単独=_ans(alone.ask(spec["問い"])), 言い直し=dict(生=raw, 渡した行=passed), その後=_ans(after.ask(spec["問い"])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--host", default="127.0.0.1:11447")
    ap.add_argument("--model", default="gemma4:12b-it-qat")
    ap.add_argument("--reader", default="場所", choices=sorted(READERS))
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    secs, parse = [], B._real_parse()
    res = compare(spec, R.ollama(a.host, a.model, secs), lambda: B.Bot(parse=parse), a.reader)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(dict(版=[Y.VERSION, B.VERSION], 設定=dict(モデル=a.model, 読み手の指示=a.reader, 問い=spec["問い"], LLMの呼び出し=len(secs), LLMの秒=round(sum(secs), 1)), 条件ごと=res),
                  f, ensure_ascii=False, indent=1, default=str)
    for name, r in res.items():
        print(name, "| 単独", r["単独"]["返事"], r["単独"]["種類"], "| 渡した行", len(r["言い直し"]["渡した行"]), "| その後", r["その後"]["返事"], r["その後"]["種類"], r["その後"]["保留の理由"] or "")


if __name__ == "__main__":
    main()
