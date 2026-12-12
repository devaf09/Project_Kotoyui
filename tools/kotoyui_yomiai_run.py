"""読み合い v0.1 の道具。本文のファイルを区切って、LLM の 2 役 + 確かめ役と、ことゆいで読み合う。

  python tools/kotoyui_yomiai_run.py --text 本文.txt --out 記録.json [--host 127.0.0.1:11447] [--model gemma4:12b-it-qat]
      [--lines 4] [--chunks 6] [--per-day 3] [--skip 0] [--core 循環] [--plugin 核.py] [--mark --note --link] [--listener 本文|言い直し] [--replay 前の記録.json]
本文は 1 行に 1 文か 1 段落（空行は飛ばす）。--lines 行ずつを 1 区切りにし、--skip 区切りを飛ばして --chunks 区切りだけ読む。
LLM は Ollama の /api/chat（温度 0、種 0、think なし）。同じ入力なら同じ返事に成る設定で呼ぶ。
記録（生の出力）には本文と LLM の返事が入る。私的な本文を使う時は、記録を置き場の外へ出さない事。画面には数だけ出す。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_yomiai as Y  # noqa: E402


def ollama(host, model, log):
    def chat(system, user):
        body = dict(model=model, stream=False, think=False, messages=[dict(role="system", content=system), dict(role="user", content=user)],
                    options=dict(temperature=0, seed=0, num_ctx=4096, num_predict=200))
        req = urllib.request.Request(f"http://{host}/api/chat", data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=600) as res:
            out = json.loads(res.read().decode("utf-8"))["message"]["content"]
        log.append(round(time.time() - t0, 1))
        return out
    return chat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--host", default="127.0.0.1:11447")
    ap.add_argument("--model", default="gemma4:12b-it-qat")
    ap.add_argument("--lines", type=int, default=4)
    ap.add_argument("--chunks", type=int, default=6)
    ap.add_argument("--per-day", type=int, default=3)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--core", default="循環")
    ap.add_argument("--plugin", action="append", default=[], help="register を呼ぶ自作の核のファイル（例 tools/kotoyui_word_base_core.py。350・351 節）")
    ap.add_argument("--listener", default="本文", choices=["本文", "言い直し"])
    ap.add_argument("--replay", default=None, help="前の実行の記録。読み手の言い直し・聞き手の問い・読み手の答えを写す（v0.3）")
    for f in ("mark", "note", "link"):
        ap.add_argument("--" + f, action="store_true")
    a = ap.parse_args()
    for f in a.plugin:
        import runpy
        runpy.run_path(f, init_globals=dict(kotoyui_bot=B))
    with open(a.text, encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    chunks = [lines[i:i + a.lines] for i in range(0, len(lines), a.lines)][a.skip:a.skip + a.chunks]
    secs = []
    bot = B.Bot(core=a.core, **{k: True for k in ("mark", "note", "link") if getattr(a, k)})
    replay = None
    if a.replay:
        with open(a.replay, encoding="utf-8") as f:
            replay = json.load(f)["区切りごと"]
    res = Y.read_together(chunks, ollama(a.host, a.model, secs), bot, a.per_day, a.listener, replay)
    res["設定"] = dict(モデル=a.model, 区切りの行数=a.lines, 区切り=len(chunks), 飛ばした区切り=a.skip, 日ごとの区切り=a.per_day, 核=a.core, 核のファイル=[os.path.basename(f) for f in a.plugin], 聞き手が見る物=a.listener, 写しの元=os.path.basename(a.replay) if a.replay else None,
                     LLMの呼び出し=len(secs), LLMの秒=round(sum(secs), 1))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(dict(設定=res["設定"], 集計=res["集計"]), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
