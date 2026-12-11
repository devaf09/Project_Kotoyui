"""小さな BOT の入口 v0.1 を、手で話しかけて試す道具。

  python tools/kotoyui_bot_cli.py [--core 循環] [--mark --note --link] [--load 状態.json] [--script 台本.txt] [--log 記録.json] [--save 状態.json]
--core = 中身（核）の名。既定は 循環（小さな認知循環 v0.1）。--plugin <file.py> で、register を呼ぶ自作の核のファイルを読み込める。
1 行ずつ打つ。「？」か「?」で終わる行は問い、それ以外は BOT に渡す行。
  /翌日 = 日を進める   /保存 <path> = 状態を保存   /状態 = 経験と今日の行数を見る   /終わり = 終わる
--script を渡すと、ファイルの行を順に打ったのと同じに動く（試験用。空行と # の行は飛ばす）。--log に問いごとの記録（生の出力）を書く。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402


def step(bot, line, log):
    if line.startswith("/翌日"):
        return f"（{bot.next_day()} 日目）"
    if line.startswith("/保存"):
        bot.save(line.split(None, 1)[1])
        return "（保存した）"
    if line.startswith("/状態"):
        exp, n = bot.experience(), sum("行" in s for s in bot.today)
        if not isinstance(exp, dict) or "経験" not in exp:
            return "（今日の行 %d、経験 %s）" % (n, exp)
        return "（今日の行 %d、経験 %s、未確認 %s）" % (n, [(e["出どころ"], e["結果"]) for e in exp["経験"]], [p["物"] for p in exp["未確認"]])
    if line.rstrip().endswith(("？", "?")):
        r = bot.ask(line)
        log.append(dict(問い=line, 返事=r["返事"], 種類=r["種類"], 回答=r["回答"], 保留の理由=r["保留の理由"], 根拠=r["根拠"]))
        return "BOT> %s　［%s%s］" % (r["返事"], r["種類"], "・" + r["保留の理由"] if r["保留の理由"] else "")
    bot.say(line)
    return None


def main():
    ap = argparse.ArgumentParser()
    for f in ("mark", "note", "link"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--core", default="循環")
    ap.add_argument("--plugin", action="append", default=[], help="register を呼ぶ自作の核のファイル（何個でも）")
    ap.add_argument("--save", help="終わった時の状態を保存する先")
    ap.add_argument("--load")
    ap.add_argument("--script")
    ap.add_argument("--log")
    a = ap.parse_args()
    for f in a.plugin:
        import runpy
        runpy.run_path(f, init_globals=dict(kotoyui_bot=B))
    flags = {k: True for k in ("mark", "note", "link") if getattr(a, k)}
    bot = B.Bot.load(a.load) if a.load else B.Bot(core=a.core, **flags)
    log, src = [], open(a.script, encoding="utf-8") if a.script else sys.stdin
    print(B.VERSION, "（/終わり で終わる）", flush=True)
    for line in src:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("/終わり"):
            break
        if a.script:
            print(">", line)
        out = step(bot, line, log)
        if out:
            print(out, flush=True)
    if a.save:
        bot.save(a.save)
    if a.log:
        with open(a.log, "w", encoding="utf-8") as f:
            json.dump(dict(版=B.VERSION, 核=bot.core_name, 切り替え=bot.flags, 問いごと=log, 最後の状態=bot.state()), f, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
