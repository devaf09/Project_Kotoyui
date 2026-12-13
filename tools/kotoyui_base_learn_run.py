"""聞き返しへの返事を取り込み、その場で答え直し、候補の形の経験を翌日読み出す（研究担当 #910、道具の中だけ、開発用の比較 1 回）。

  python tools/kotoyui_base_learn_run.py --input <仕様.json> --out <出力.json> --start <E1.json> --state-dir <新しい状態の置き場>
仕様.json = {"場面": [{"名": 名, "行": [行], "問い": 文, "返事": 行, "反転の返事": 行（無くてもよい）}], "分からない返事": 行, "翌日": [{"名", "行", "問い"}]}
人が読んだ答え・期待は入れない（入っていたら止まる）。
群（どれも --start の写しから。核は「語の性質＋前の行＋答え直し」）:
  経験あり = 場面ごとの返事を聞き、候補の形の経験を残す。 保存なし = 同じ返事を聞くが、残さない（keep=False）。
  分からない = どの場面でも「分からない返事」を聞く。 反転 = 「反転の返事」が在る場面だけそれを聞き、ほかは返事を聞く（在る場面が無ければ群を作らない）。
初日の側: 場面ごとに 1 日。行を聞かせ、問い（1 回目）、返事の行、同じ問い（2 回目）、日を進める。場面が終わるごとに持ち越しだけが残る。
翌日の側: 群の保存状態を例ごとに読み直し、その例の行だけを聞かせて 1 度問う。測定の例からは保存しない。
記録: 初日の 1 回目・2 回目の返事、残した経験（形だけ）、翌日の返事と、候補ごとの形・支持。--start のファイルは書き換えない（前後の sha256）。
手で置いた値: 無し（並べ方だけ。核の手で置いた値は核の説明のとおり）。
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
import kotoyui_prev_base_core as PB  # noqa: E402

KEYS = ("返事", "種類", "回答", "聞き返し", "保留の理由", "根拠", "語の性質の使用", "前の行の候補", "答え直し")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def groups(spec):
    g = {"経験あり": dict(keep=True, reply=lambda sc: sc["返事"]),
         "保存なし": dict(keep=False, reply=lambda sc: sc["返事"]),
         "分からない": dict(keep=True, reply=lambda sc: spec["分からない返事"])}
    if any("反転の返事" in sc for sc in spec["場面"]):
        g["反転"] = dict(keep=True, reply=lambda sc: sc.get("反転の返事", sc["返事"]))
    return g


def pick(r):
    return {k: r.get(k) for k in KEYS}


def run(spec, parse, start, state_dir):
    assert set(spec) == {"場面", "分からない返事", "翌日"}, sorted(spec)
    for sc in spec["場面"]:
        assert set(sc) <= {"名", "行", "問い", "返事", "反転の返事"}, sc
    for q in spec["翌日"]:
        assert set(q) <= {"名", "行", "問い"}, q
    os.makedirs(state_dir, exist_ok=True)
    before = sha(start)
    day1, states = {}, {}
    for name, g in groups(spec).items():
        st = B.Bot.load(start, parse=parse)
        bot = B.Bot(parse=parse, core=PB.NAME2, mind=st.mind, today=st.today, keep=g["keep"])
        bot.days = getattr(st, "days", 1)
        rows = []
        for sc in spec["場面"]:
            for s in sc["行"]:
                bot.say(s)
            r1 = bot.ask(sc["問い"])
            reply = g["reply"](sc)
            bot.say(reply)
            r2 = bot.ask(sc["問い"])
            rows.append(dict(名=sc.get("名"), 聞いた返事=reply, 一回目=pick(r1), 二回目=pick(r2)))
            bot.next_day()
        path = os.path.join(state_dir, name + ".json")
        bot.save(path)
        day1[name] = rows
        states[name] = dict(ファイル=name + ".json", sha256=sha(path), 残した経験=bot.mind.get(PB.KEEP, []),
                            基準を要る語=sorted(bot.mind["基準を要る語"]))
    day2 = []
    for q in spec["翌日"]:
        per = {}
        for name in states:
            b = B.Bot.load(os.path.join(state_dir, name + ".json"), parse=parse)
            for s in q["行"]:
                b.say(s)
            per[name] = pick(b.ask(q["問い"]))
        day2.append(dict(名=q.get("名"), 行=q["行"], 問い=q["問い"], 群ごと=per))
    return dict(始めの状態=dict(sha256=before, 書き換えなし=before == sha(start)), 状態=states, 初日=day1, 翌日=day2)


def brief(res):
    cand = lambda r: [[c["句"], c["支持"]] for c in (r["前の行の候補"] or {}).get("候補", [])] if r.get("前の行の候補") else None  # noqa: E731
    return dict(始めの状態=res["始めの状態"],
                初日={g: [dict(名=x["名"], 一回目=[x["一回目"]["返事"], x["一回目"]["種類"]], 二回目=[x["二回目"]["返事"], x["二回目"]["種類"]]) for x in rows] for g, rows in res["初日"].items()},
                残した経験の数={g: len(s["残した経験"]) for g, s in res["状態"].items()},
                翌日=[dict(名=r["名"], 群ごと={g: dict(返事=[v["返事"], v["種類"]], 候補と支持=cand(v)) for g, v in r["群ごと"].items()}) for r in res["翌日"]])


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
    out = dict(版=[PB.VERSION2, PB.W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(brief(res), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
