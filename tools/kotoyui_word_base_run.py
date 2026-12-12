"""基準を尋ねた経験の対照 P / E / C（研究担当 #868・#871、道具の中だけ、開発用の比較 1 回）。

  python tools/kotoyui_word_base_run.py --input <仕様.json> --out <出力.json> --state-dir <状態の置き場> [--reuse]
--reuse（352 節）: 初日は流さず、状態の置き場に在る P1・E1・C1 をそのまま読んで、翌日の問いだけを問う。仕様は {"翌日": [...]} だけ。
  状態ファイルは書き換えない（前後の sha256 を記録する）。
仕様.json = {"初日の行": [行], "台本の聞き返し": 文, "返事": {"E": [行], "C": [行]}, "翌日": [{"名": 名, "行": [行], "問い": 文}, ...]}
人が読んだ答え・期待は入れない（入っていたら止まる）。
流れ（BOT の口 kotoyui_bot の say / ask / next_day / save / load だけを使う）:
  1. 核「語の性質」（tools/kotoyui_word_base_core.py）で、初日の行を聞かせ、台本の聞き返しを入れて、返事の前の状態を保存（P0）。
  2. P0 から 3 つに分ける。P = 返事なし、E = 返事 E の行、C = 返事 C の行。それぞれ /翌日 をして保存（P1・E1・C1）。
  3. 翌日の問いごとに、各群の保存状態を新しく読み直し、その問いの行だけを聞かせて問う（初日の文・聞き返し・返事は再掲しない）。
記録: 状態ファイルごとの sha256 と、基準を要る語（出典付き）、学びの記録、問いごとの返事・種類・循環の回答・語の性質の使用。
保存・再開できた事、状態が変わった事、翌日の返事が変わった事は別の欄に書く（保存できた事だけで学習成功に数えない）。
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
import kotoyui_word_base_core as W  # noqa: E402

ALLOWED = {"初日の行", "台本の聞き返し", "返事", "翌日"}
GROUPS = ("P", "E", "C")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run(spec, parse, state_dir):
    assert set(spec) <= ALLOWED, sorted(set(spec) - ALLOWED)
    assert set(spec["返事"]) == {"E", "C"}
    for q in spec["翌日"]:
        assert set(q) <= {"名", "行", "問い"}, q
    os.makedirs(state_dir, exist_ok=True)
    bot = B.Bot(parse=parse, core=W.NAME)
    for s in spec["初日の行"]:
        bot.say(s)
    W.scripted_ask(bot, spec["台本の聞き返し"])
    p0 = os.path.join(state_dir, "P0.json")
    bot.save(p0)
    states = dict(P0=dict(ファイル="P0.json", sha256=sha(p0)))
    for g in GROUPS:
        b = B.Bot.load(p0, parse=parse)
        for s in ([] if g == "P" else spec["返事"][g]):
            b.say(s)
        b.next_day()
        path = os.path.join(state_dir, g + "1.json")
        b.save(path)
        again = B.Bot.load(path, parse=parse)
        states[g + "1"] = dict(ファイル=g + "1.json", sha256=sha(path), 再開して同じ=again.state() == b.state(),
                               基準を要る語=b.mind["基準を要る語"], 学びの記録=b.mind.get("学びの記録", []),
                               循環の経験=[(e["出どころ"], e["結果"]) for e in b.mind["循環"]["経験"]["経験"]])
    rows = []
    for q in spec["翌日"]:
        per = {}
        for g in GROUPS:
            b = B.Bot.load(os.path.join(state_dir, g + "1.json"), parse=parse)
            for s in q["行"]:
                b.say(s)
            r = b.ask(q["問い"])
            per[g] = dict(返事=r["返事"], 種類=r["種類"], 循環の回答=r["回答"], 聞き返し=r["聞き返し"], 保留の理由=r["保留の理由"],
                          根拠=r["根拠"], 見た行=r["見た行"], 語の性質の使用=r["語の性質の使用"], 基準を要る語=r["基準を要る語"])
        rows.append(dict(名=q.get("名"), 行=q["行"], 問い=q["問い"], 群ごと=per,
                         返事が群で違う=len({per[g]["返事"] for g in GROUPS}) > 1))
    return dict(状態=states, 翌日=rows,
                別の欄=dict(保存と再開=all(v.get("再開して同じ", True) for v in states.values()),
                           状態が群で違う=len({json.dumps(states[g + "1"]["基準を要る語"], ensure_ascii=False, sort_keys=True) for g in GROUPS}) > 1,
                           翌日の返事が群で違う問い=[r["名"] for r in rows if r["返事が群で違う"]]))


def reuse(spec, parse, state_dir):
    """保存済みの P1・E1・C1 から、翌日の問いだけを問う。"""
    assert set(spec) == {"翌日"}, sorted(spec)
    before = {g: sha(os.path.join(state_dir, g + "1.json")) for g in GROUPS}
    rows = []
    for q in spec["翌日"]:
        assert set(q) <= {"名", "行", "問い"}, q
        per = {}
        for g in GROUPS:
            b = B.Bot.load(os.path.join(state_dir, g + "1.json"), parse=parse)
            for s in q["行"]:
                b.say(s)
            r = b.ask(q["問い"])
            per[g] = dict(返事=r["返事"], 種類=r["種類"], 循環の回答=r["回答"], 聞き返し=r["聞き返し"], 保留の理由=r["保留の理由"],
                          根拠=r["根拠"], 見た行=r["見た行"], 語の性質の使用=r["語の性質の使用"], 基準を要る語=r["基準を要る語"])
        rows.append(dict(名=q.get("名"), 行=q["行"], 問い=q["問い"], 群ごと=per,
                         返事が群で違う=len({per[g]["返事"] for g in GROUPS}) > 1))
    after = {g: sha(os.path.join(state_dir, g + "1.json")) for g in GROUPS}
    return dict(状態=dict(読んだ状態={g + "1": before[g] for g in GROUPS}, 書き換えなし=before == after), 翌日=rows,
                別の欄=dict(翌日の返事が群で違う問い=[r["名"] for r in rows if r["返事が群で違う"]]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--state-dir", required=True)
    ap.add_argument("--reuse", action="store_true")
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = (reuse if a.reuse else run)(spec, B._real_parse(), a.state_dir)
    out = dict(版=[W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(dict(別の欄=res["別の欄"], 翌日=[dict(名=r["名"], 返事={g: (r["群ごと"][g]["返事"], r["群ごと"][g]["種類"]) for g in GROUPS}) for r in res["翌日"]]),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
