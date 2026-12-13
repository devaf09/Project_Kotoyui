"""前の行の候補の接続あり・なしを、保存済みの P1・E1・C1（349 節）から比べる（研究担当 #907、道具の中だけ、開発用の比較 1 回）。

  python tools/kotoyui_prev_base_run.py --input <仕様.json> --out <出力.json> --state-dir <P1・E1・C1 の置き場>
仕様.json = {"翌日": [{"名": 名, "行": [行], "問い": 文}, ...]}。人が読んだ答え・期待は入れない（入っていたら止まる）。
例ごと・群ごと（P / E / C）・接続ごと（なし = 核「語の性質」、あり = 核「語の性質＋前の行」）に、保存状態を新しく読み直し、その例の行だけを聞かせて問う。
状態ファイルは書き換えない（前後の sha256 を記録する）。例どうしは混ざらない。測定の例から経験を保存しない。
記録: 返事・種類・循環の回答・聞き返し・保留の理由・根拠・語の性質の使用・前の行の候補（句・述語・係り方・助詞・行・経路）・循環の候補。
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
import kotoyui_word_base_core as W  # noqa: E402

GROUPS = ("P", "E", "C")
MODES = (("なし", W.NAME), ("あり", PB.NAME))
KEYS = ("返事", "種類", "回答", "聞き返し", "保留の理由", "根拠", "候補", "語の性質の使用", "前の行の候補", "基準を要る語")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run(spec, parse, state_dir):
    assert set(spec) == {"翌日"}, sorted(spec)
    paths = {g: os.path.join(state_dir, g + "1.json") for g in GROUPS}
    before = {g: sha(paths[g]) for g in GROUPS}
    rows = []
    for q in spec["翌日"]:
        assert set(q) <= {"名", "行", "問い"}, q
        per = {}
        for g in GROUPS:
            per[g] = {}
            for label, core in MODES:
                st = B.Bot.load(paths[g], parse=parse)
                b = B.Bot(parse=parse, core=core, mind=st.mind, today=st.today, **st.flags)
                for s in q["行"]:
                    b.say(s)
                r = b.ask(q["問い"])
                per[g][label] = {k: r.get(k) for k in KEYS}
        rows.append(dict(名=q.get("名"), 行=q["行"], 問い=q["問い"], 群ごと=per,
                         接続で返事が変わった群=[g for g in GROUPS if per[g]["なし"]["返事"] != per[g]["あり"]["返事"]]))
    after = {g: sha(paths[g]) for g in GROUPS}
    return dict(状態=dict(読んだ状態={g + "1": before[g] for g in GROUPS}, 書き換えなし=before == after), 翌日=rows,
                別の欄=dict(Eだけで変わった例=[r["名"] for r in rows if r["接続で返事が変わった群"] == ["E"]],
                           全群で変わった例=[r["名"] for r in rows if r["接続で返事が変わった群"] == list(GROUPS)],
                           変わらなかった例=[r["名"] for r in rows if not r["接続で返事が変わった群"]]))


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
    out = dict(版=[PB.VERSION, W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    short = [dict(名=r["名"], 返事={g: {m: [r["群ごと"][g][m]["返事"], r["群ごと"][g][m]["種類"]] for m, _ in MODES} for g in GROUPS}) for r in res["翌日"]]
    sys.stdout.buffer.write((json.dumps(dict(状態=res["状態"], 別の欄=res["別の欄"], 翌日=short), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
