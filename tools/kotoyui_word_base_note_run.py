"""前の行に基準の候補が在る時、既存の「出来事の控え v0.1」で、何をどうするよう求めたかが読めているかを見る（研究担当 #882、観測だけ）。

  python tools/kotoyui_word_base_note_run.py --input <仕様.json> --out <出力.json>
仕様.json = {"対": [{"名": 名, "行": [行, ...]}, ...]}。人が読んだ答え・期待は入れない（入っていたら止まる）。
行ごとに、既存の出来事の控え（intervention/i49zzzzz_event_note.note）を通し、述語ごとの 原形・付いた名詞（句・係り方・助詞）を並べる。
答え・経験・語の性質は変えない（BOT も核も通さない）。新しい決まり・語の表は無い。
手で置いた値: 無し（並べ方だけ）。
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
import i49zzzzz_event_note as N  # noqa: E402


def run(spec, parse):
    assert set(spec) == {"対"}, sorted(spec)
    out = []
    for pair in spec["対"]:
        assert set(pair) <= {"名", "行"}, pair
        rows = []
        for i, s in enumerate(pair["行"], 1):
            n = N.note(i, s, parse)
            rows.append(dict(行=i, 述語=[dict(原形=p["原形"], 名詞=[dict(句=x["句"], 係り方=x["係り方"], 助詞=x["助詞"]) for x in p["名詞"]]) for p in n["述語"]]))
        out.append(dict(名=pair.get("名"), 行ごと=rows))
    return dict(版=N.VERSION, 対=out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.input, "rb") as f:
        raw = f.read()
    from i49zzzzz_shiori_run import make_parse
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(json.loads(raw.decode("utf-8")), make_parse())
    res.update(コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=hashlib.sha256(raw).hexdigest()))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps([dict(名=p["名"], 行ごと=[[(q["原形"], [(x["句"], x["係り方"]) for x in q["名詞"]]) for q in r["述語"]] for r in p["行ごと"]]) for p in res["対"]], ensure_ascii=False))


if __name__ == "__main__":
    main()
