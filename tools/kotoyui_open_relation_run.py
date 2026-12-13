"""解消した開いた問いを、候補の形の経験へ渡し、翌日の別の対象で支持と発話を見る（研究担当 #922、道具の中だけ、開発用の比較 1 回）。

  python tools/kotoyui_open_relation_run.py --input <仕様.json> --out <出力.json> --start <E1.json> --state-dir <新しい状態の置き場>
仕様.json = {"初日": {"行": [行], "返事": {"E": 行, "C": 行, "R": 行（無くてもよい）}, "確かめの問い": 文}, "翌日": [{"名": 名, "入力": [行 か "◇"]}]}
人が読んだ答え・期待は入れない。"◇" は外から与える発話の機会（本文に入れない）。問いは台本から挿し込まない。
群（どれも --start の写しから。核は「語の性質＋開いた問い＋関係の経験」）:
  P = 初日を通さない（今回の関係の経験を積む前の写し）。 E = 初日の返事 E を聞き、解消した関係（候補の形）を残す。
  C = 同じ形の返事 C を聞き、当日は解消するが、残さない（keep=False）。 R = 返事 R（反転）を聞いて残す（在る時だけ）。
初日: 行を渡す → ◇（発話が無ければ「未成立」と記す。先へは進める）→ 返事の行 → 日を進めて保存。採点の問いは挟まない。
  別の写しで同じ事をした後に「確かめの問い」を 1 度だけ問い、答え直しを見る（この写しは保存しない）。
翌日: 群の保存状態を例ごとに読み直し、入力を 1 つずつ渡す。行の後は開いた問い（候補ごとの形と支持）を読むだけで記す。
  ◇ では機会を与えて、動き（発話・待つ・黙る）と発話を記す。測定の例からは保存しない。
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
import kotoyui_prev_base_core as PB  # noqa: E402

MARK = "◇"
KEEPS = {"P": True, "E": True, "C": False, "R": True}


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def fresh(start, parse, keep):
    st = B.Bot.load(start, parse=parse)
    bot = B.Bot(parse=parse, core=OQ.NAME2, mind=st.mind, today=st.today, keep=keep)
    bot.days = getattr(st, "days", 1)
    return bot


def feed(bot, items):
    log = []
    for x in items:
        if x == MARK:
            r = OQ.chance(bot)
            log.append(dict(入力=MARK, 動き=r["動き"], 発話=r["返事"], 開いた問い=bot.core.open_state(bot.mind, bot.today)))
        else:
            bot.say(x)
            log.append(dict(入力="行", 開いた問い=bot.core.open_state(bot.mind, bot.today)))
    return log


def run(spec, parse, start, state_dir):
    assert set(spec) == {"初日", "翌日"}, sorted(spec)
    d1 = spec["初日"]
    assert set(d1) == {"行", "返事", "確かめの問い"} and set(d1["返事"]) <= {"E", "C", "R"}, d1
    for q in spec["翌日"]:
        assert set(q) <= {"名", "入力"}, q
    os.makedirs(state_dir, exist_ok=True)
    before = sha(start)
    day1, states = {}, {}
    for g in ("P", "E", "C", "R"):
        if g != "P" and g not in d1["返事"]:
            continue
        bot = fresh(start, parse, KEEPS[g])
        if g != "P":
            script = list(d1["行"]) + [MARK, d1["返事"][g]]
            log = feed(bot, script)
            spoke = [s for s in log if s["入力"] == MARK][0]["動き"] == OQ.SPEAK
            other = fresh(start, parse, KEEPS[g])
            feed(other, script)
            r = other.ask(d1["確かめの問い"])
            day1[g] = dict(聞いた返事=d1["返事"][g], 経過=log, 成立=spoke,
                           確かめ=dict(返事=r["返事"], 種類=r["種類"], 答え直し=r.get("答え直し")))
            bot.next_day()
        path = os.path.join(state_dir, g + ".json")
        bot.save(path)
        states[g] = dict(ファイル=g + ".json", sha256=sha(path), 残した経験=bot.mind.get(PB.KEEP, []), 基準を要る語=sorted(bot.mind["基準を要る語"]))
    day2 = []
    for q in spec["翌日"]:
        per = {}
        for g in states:
            per[g] = feed(B.Bot.load(os.path.join(state_dir, g + ".json"), parse=parse), q["入力"])
        day2.append(dict(名=q.get("名"), 入力=q["入力"], 群ごと=per))
    after = {g: sha(os.path.join(state_dir, s["ファイル"])) for g, s in states.items()}
    return dict(始めの状態=dict(sha256=before, 書き換えなし=before == sha(start)),
                状態=states, 翌日の後も状態は同じ=all(after[g] == s["sha256"] for g, s in states.items()), 初日=day1, 翌日=day2)


def brief(res):
    def sup(o):
        return [[x["対象"], "尋ねた" if x["尋ねた"] else "まだ", x["解消"]["基準"] if x["解消"] else "未解決", [[c["句"], c["支持"]] for c in x["候補と支持"]]] for x in o]

    def steps(log):
        return [[s["入力"], s.get("動き"), s.get("発話"), sup(s["開いた問い"])] for s in log]
    return dict(始めの状態=res["始めの状態"], 翌日の後も状態は同じ=res["翌日の後も状態は同じ"],
                初日={g: dict(成立=v["成立"], 経過=steps(v["経過"]), 確かめ=[v["確かめ"]["返事"], v["確かめ"]["種類"]]) for g, v in res["初日"].items()},
                残した経験={g: s["残した経験"] for g, s in res["状態"].items()},
                翌日=[dict(名=r["名"], 群ごと={g: steps(v) for g, v in r["群ごと"].items()}) for r in res["翌日"]])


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
