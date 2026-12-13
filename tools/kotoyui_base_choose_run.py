"""候補の選び方 3 通り（全部 / 平均差 / 類似）を、同じ入力・同じ保存状態で比べる（研究担当 #913、診断、道具の中だけ、開発用の比較 1 回）。

  python tools/kotoyui_base_choose_run.py --input <仕様.json> --out <出力.json> --states <359 節の状態の置き場> --state-dir <新しい状態の置き場>
仕様.json = {"追加の場面": [{"名", "行": [行], "問い", "返事"}], "翌日": [{"名", "行", "問い"}]}。人が読んだ答え・期待は入れない。
群: 経験あり・反転・保存なし = --states の保存状態をそのまま読む（書き換えない）。
    経験を足した群 = 経験あり の写しに、追加の場面を 359 節と同じ手順（場面ごとに 1 日。行、問い、返事の行、同じ問い、日を進める。選び方は「全部」）で聞かせて保存。
翌日: 例ごと・群ごと・選び方ごとに、保存状態を読み直し、その例の行だけを聞かせて 1 度問う。測定の例からは保存しない。
記録: 返事・種類・候補ごとの形・平均差・類似・残した句。追加の場面の 1 回目・2 回目の返事と、残した経験（形だけ）。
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

BASE = ("経験あり", "反転", "保存なし")
MORE = "経験を足した群"
MODES = (PB.ALL, PB.DIFF, PB.LIKE)
KEYS = ("返事", "種類", "回答", "聞き返し", "保留の理由", "根拠", "語の性質の使用", "前の行の候補", "答え直し")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def bot_from(path, parse, mode):
    st = B.Bot.load(path, parse=parse)
    b = B.Bot(parse=parse, core=PB.NAME3, mind=st.mind, today=st.today, keep=st.flags.get("keep", True), mode=mode)
    b.days = getattr(st, "days", 1)
    return b


def run(spec, parse, states, state_dir):
    assert set(spec) == {"追加の場面", "翌日"}, sorted(spec)
    for sc in spec["追加の場面"]:
        assert set(sc) <= {"名", "行", "問い", "返事"}, sc
    for q in spec["翌日"]:
        assert set(q) <= {"名", "行", "問い"}, q
    os.makedirs(state_dir, exist_ok=True)
    paths = {g: os.path.join(states, g + ".json") for g in BASE}
    before = {g: sha(p) for g, p in paths.items()}
    bot = bot_from(paths["経験あり"], parse, PB.ALL)
    added = []
    for sc in spec["追加の場面"]:
        for s in sc["行"]:
            bot.say(s)
        r1 = bot.ask(sc["問い"])
        bot.say(sc["返事"])
        r2 = bot.ask(sc["問い"])
        added.append(dict(名=sc.get("名"), 一回目=[r1["返事"], r1["種類"]], 二回目=[r2["返事"], r2["種類"]]))
        bot.next_day()
    paths[MORE] = os.path.join(state_dir, MORE + ".json")
    bot.save(paths[MORE])
    kept = {}
    for g, p in paths.items():
        with open(p, encoding="utf-8") as f:
            kept[g] = json.load(f)["持ち越し"].get(PB.KEEP, [])
    rows = []
    for q in spec["翌日"]:
        per = {}
        for g, p in paths.items():
            per[g] = {}
            for m in MODES:
                b = bot_from(p, parse, m)
                for s in q["行"]:
                    b.say(s)
                r = b.ask(q["問い"])
                per[g][m] = {k: r.get(k) for k in KEYS}
        rows.append(dict(名=q.get("名"), 行=q["行"], 問い=q["問い"], 群ごと=per))
    return dict(読んだ状態=dict(sha256=before, 書き換えなし=before == {g: sha(paths[g]) for g in BASE}),
                足した状態=dict(ファイル=MORE + ".json", sha256=sha(paths[MORE]), 追加の場面=added),
                残した経験=kept, 翌日=rows)


def brief(res):
    def one(v):
        pb = v[PB.ALL].get("前の行の候補")
        return dict(返事={m: v[m]["返事"] for m in MODES}, 種類=v[PB.ALL]["種類"],
                    候補=[[c["句"], c["平均差"], c["類似"]] for c in pb["候補"]] if pb and pb.get("候補") else None)
    return dict(読んだ状態=res["読んだ状態"], 足した状態=res["足した状態"], 残した経験の数={g: len(v) for g, v in res["残した経験"].items()},
                翌日=[dict(名=r["名"], 群ごと={g: one(v) for g, v in r["群ごと"].items()}) for r in res["翌日"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--states", required=True)
    ap.add_argument("--state-dir", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(spec, B._real_parse(), a.states, a.state_dir)
    out = dict(版=[PB.VERSION3, PB.W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(brief(res), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
