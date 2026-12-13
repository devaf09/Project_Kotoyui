"""開いた問いの口の有無を、同じ入力・同じ保存状態で比べる（研究担当 #919、道具の中だけ、開発用の比較 1 回）。

  python tools/kotoyui_open_question_run.py --input <仕様.json> --out <出力.json> --state-dir <P1・E1 の置き場>
仕様.json = {"例": [{"名": 名, "入力": [行 か "◇", ...]}, ...], "比べる問い": 文}。"◇" は発話の機会（本文に入れない）。期待は入れない。
群 P / E（349 節の保存状態の写し）× 口（あり = 核「語の性質＋開いた問い」、なし = 核「語の性質＋前の行＋答え直し」。359 節の基準）。
流れ: 入力を 1 つずつ渡す。行の後は、今の開いた問いを読むだけで記録する（口なしは、記録する物が無い）。
  ◇ では、口ありは機会を与えて出力（発話・待つ・黙る）を記録する。口なしは機会を受ける口が無いので、何も渡さない。
  比べる問いは、別の写しで同じ入力を渡した後に 1 度だけ問う。
状態ファイルは書き換えない（前後の sha256）。翌日へは何も保存しない。手で置いた値: 無し（並べ方だけ）。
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

GROUPS = ("P", "E")
MARK = "◇"
ON, OFF = "あり", "なし"


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def make(path, parse, mouth):
    st = B.Bot.load(path, parse=parse)
    if mouth == ON:
        return B.Bot(parse=parse, core=OQ.NAME, mind=st.mind, today=st.today)
    return B.Bot(parse=parse, core=PB.NAME2, mind=st.mind, today=st.today, keep=False)


def feed(bot, items, mouth, log=None):
    for x in items:
        if x == MARK:
            if mouth == ON:
                r = OQ.chance(bot)
                if log is not None:
                    log.append(dict(入力=MARK, 動き=r["動き"], 発話=r["返事"], 開いた問い=r["開いた問い"]))
            elif log is not None:
                log.append(dict(入力=MARK, 動き="機会を受ける口が無い", 発話=None, 開いた問い=None))
        else:
            bot.say(x)
            if log is not None:
                log.append(dict(入力="行", 開いた問い=bot.core.open_state(bot.mind, bot.today) if mouth == ON else None))


def run(spec, parse, state_dir):
    assert set(spec) == {"例", "比べる問い"}, sorted(spec)
    paths = {g: os.path.join(state_dir, g + "1.json") for g in GROUPS}
    before = {g: sha(paths[g]) for g in GROUPS}
    rows = []
    for ex in spec["例"]:
        assert set(ex) <= {"名", "入力"}, ex
        per = {}
        for g in GROUPS:
            per[g] = {}
            for mouth in (ON, OFF):
                log = []
                feed(make(paths[g], parse, mouth), ex["入力"], mouth, log)
                b = make(paths[g], parse, mouth)
                feed(b, ex["入力"], mouth)
                r = b.ask(spec["比べる問い"])
                per[g][mouth] = dict(経過=log, 比べる問い=dict(返事=r["返事"], 種類=r["種類"], 聞き返し=r["聞き返し"], 保留の理由=r["保留の理由"],
                                                       根拠=r["根拠"], 答え直し=r.get("答え直し"), 開いた問い=r.get("開いた問い")))
        rows.append(dict(名=ex.get("名"), 入力=ex["入力"], 群ごと=per))
    return dict(読んだ状態=dict(sha256=before, 書き換えなし=before == {g: sha(paths[g]) for g in GROUPS}), 例=rows)


def brief(res):
    def op(o):
        return None if o is None else [[x["対象"], x["語"], x["行"], "尋ねた" if x["尋ねた"] else "まだ", x["解消"]["基準"] if x["解消"] else "未解決"] for x in o]

    def one(v):
        return dict(経過=[[s["入力"], s.get("動き"), s.get("発話"), op(s["開いた問い"])] for s in v["経過"]],
                    比べる問い=[v["比べる問い"]["返事"], v["比べる問い"]["種類"]])
    return dict(読んだ状態=res["読んだ状態"], 例=[dict(名=r["名"], 群ごと={g: {m: one(x) for m, x in v.items()} for g, v in r["群ごと"].items()}) for r in res["例"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--state-dir", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(spec, B._real_parse(), a.state_dir)
    out = dict(版=[OQ.VERSION, PB.VERSION2, OQ.W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(brief(res), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
