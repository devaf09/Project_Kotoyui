"""開いた問いから残す関係の経験を、場面を足して 2〜3 件にし、翌日の支持の差を見る（研究担当 #925、道具の中だけ、開発用の診断 1 回）。

  python tools/kotoyui_open_relation_more_run.py --input <仕様.json> --out <出力.json> --start <363 節の E.json> --state-dir <新しい状態の置き場>
仕様.json = {"追加": [{"名": 名, "行": [行], "返事": 行, "反対の返事": 行（無くてもよい）}], "翌日": [{"名": 名, "入力": [行 か "◇"]}]}
人が読んだ答え・期待は入れない。"◇" は外から与える発話の機会（本文に入れない）。問いは台本から挿し込まない。
状態（どれも --start から。核は「語の性質＋開いた問い＋関係の経験」、keep=True）:
  「始め」= --start そのまま。追加の場面を順に 1 つずつ、別の日として通す: 行 → ◇ → （◇ で実際に尋ねた時だけ）返事の行 → 日を進める。
  場面 i を通した後の状態を「（名）の後」として保存する。反対の返事が在る場面は、その場面の前の状態から、返事だけ替えて別に通し「（名）反対の後」として保存する。
翌日: 各状態を例ごとに読み直し、入力を 1 つずつ渡す。行の後は開いた問い（候補ごとの形と支持）を、◇ では動きと発話を記す。測定の例からは保存しない。
重複の対照: 「始め」の翌日の支持を 2 倍・3 倍した計算値（同じ形の経験を重ねた時の和）を並べる（道具の中で計算するだけ。実際には通さない）。
--start のファイルは書き換えない（前後の sha256）。手で置いた値: 無し（並べ方だけ。核の手で置いた値は核の説明のとおり）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import kotoyui_bot as B  # noqa: E402
import kotoyui_open_question_core as OQ  # noqa: E402
import kotoyui_open_relation_run as RR  # noqa: E402
import kotoyui_prev_base_core as PB  # noqa: E402

MARK = RR.MARK
FIRST = "始め"


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def scene(path, sc, reply, parse, out_path):
    bot = B.Bot.load(path, parse=parse)
    bot = B.Bot(parse=parse, core=OQ.NAME2, mind=bot.mind, today=bot.today, keep=True) if bot.core_name != OQ.NAME2 else bot
    bot.days = getattr(B.Bot.load(path, parse=parse), "days", 1)
    log = RR.feed(bot, list(sc["行"]) + [MARK])
    spoke = log[-1]["動き"] == OQ.SPEAK
    if spoke:
        log += RR.feed(bot, [reply])
    bot.next_day()
    bot.save(out_path)
    return dict(聞いた返事=reply if spoke else None, 成立=spoke, 経過=log)


def run(spec, parse, start, state_dir):
    assert set(spec) == {"追加", "翌日"}, sorted(spec)
    for sc in spec["追加"]:
        assert set(sc) <= {"名", "行", "返事", "反対の返事"}, sc
    for q in spec["翌日"]:
        assert set(q) <= {"名", "入力"}, q
    os.makedirs(state_dir, exist_ok=True)
    before = sha(start)
    paths, scenes = {FIRST: start}, {}
    prev = start
    for sc in spec["追加"]:
        name = f"{sc['名']}の後"
        p = os.path.join(state_dir, name + ".json")
        scenes[name] = scene(prev, sc, sc["返事"], parse, p)
        if "反対の返事" in sc:
            q = os.path.join(state_dir, f"{sc['名']}反対の後.json")
            scenes[f"{sc['名']}反対の後"] = scene(prev, sc, sc["反対の返事"], parse, q)
            paths[f"{sc['名']}反対の後"] = q
        paths[name] = p
        prev = p
    order = [FIRST] + [n for sc in spec["追加"] for n in (f"{sc['名']}の後", f"{sc['名']}反対の後") if n in paths]
    states = {}
    for n in order:
        mind = B.Bot.load(paths[n], parse=parse).mind
        states[n] = dict(ファイル=os.path.basename(paths[n]), sha256=sha(paths[n]), 経験の数=len(mind.get(PB.KEEP, [])), 残した経験=mind.get(PB.KEEP, []))
    day2 = []
    for q in spec["翌日"]:
        per = {}
        for n in order:
            b = B.Bot.load(paths[n], parse=parse)
            if b.core_name != OQ.NAME2:
                b = B.Bot(parse=parse, core=OQ.NAME2, mind=b.mind, today=b.today, keep=True)
            per[n] = RR.feed(b, q["入力"])
        last = [s for s in per[FIRST] if s["入力"] == "行"][-1]["開いた問い"]
        dup = {k: [[dict(句=c["句"], 支持=round(c["支持"] * k, 4)) for c in o["候補と支持"]] for o in last] for k in (2, 3)}
        day2.append(dict(名=q.get("名"), 入力=q["入力"], 状態ごと=per, 重複の計算値=dup))
    after = {n: sha(paths[n]) for n in order}
    return dict(始めの状態=dict(sha256=before, 書き換えなし=before == sha(start)), 順=order, 場面=scenes, 状態=states,
                翌日の後も状態は同じ=all(after[n] == states[n]["sha256"] for n in order), 翌日=day2)


def brief(res):
    def sup(log):
        rows = [s for s in log if s["入力"] == "行"]
        o = rows[-1]["開いた問い"] if rows else []
        return [[[c["句"], c["形"]["述語"], c["支持"]] for c in x["候補と支持"]] for x in o]

    def said(log):
        return [[s.get("動き"), s.get("発話")] for s in log if s["入力"] == MARK]
    return dict(始めの状態=res["始めの状態"], 翌日の後も状態は同じ=res["翌日の後も状態は同じ"],
                場面={n: dict(成立=v["成立"], 聞いた返事=v["聞いた返事"], 発話=said(v["経過"])) for n, v in res["場面"].items()},
                経験の数={n: s["経験の数"] for n, s in res["状態"].items()},
                翌日=[dict(名=r["名"], 支持={n: sup(v) for n, v in r["状態ごと"].items()}, 発話={n: said(v) for n, v in r["状態ごと"].items()},
                           重複の計算値=r["重複の計算値"]) for r in res["翌日"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--state-dir", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(spec, B._real_parse(), a.start, a.state_dir)
    out = dict(版=[OQ.VERSION2, PB.VERSION2, OQ.W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(brief(res), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
