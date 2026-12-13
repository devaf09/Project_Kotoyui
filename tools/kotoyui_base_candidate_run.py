"""前の行の名詞を「基準の候補」として並べる時、述語に直接付いた名詞だけの場合と、その名詞に付いた名詞を一段だけ足す場合を比べる（研究担当 #904、観測だけ）。

  python tools/kotoyui_base_candidate_run.py --input <仕様.json> --out <出力.json>
仕様.json = {"対": [{"名": 名, "行": [行, ...]}, ...]}。人が読んだ答え・期待は入れない（入っていたら止まる）。
行ごとに、既存の出来事の控え（intervention/i49zzzzz_event_note.note）の述語と付いた名詞を「直接」の候補にする。
「一段追加」は、直接の名詞に掛かる名詞（一段だけ）を、係り方と助詞を付けて足す。助詞が何でも足す（「と」を並列と決めない）。
候補ごとに 句・述語・係り方・助詞・出典の行・経路（直接 / 一段先。一段先なら、どの名詞の先か）を残す。
答え・経験・控え・核は変えない（BOT を通さない）。候補を選ぶ事も、聞き返しを作る事もしない。
手で置いた値: 足すのは一段だけ（二段先は見ない）。名詞の品詞は既存の読み出しの NOUNS。しきい値は無い。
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
import i49zzzzz_shiori_observe as O  # noqa: E402
import i49zzzzz_shiori_where as W  # noqa: E402
import i49zzzzz_shiori_yesno as Y  # noqa: E402

DIRECT, ONE = "直接", "一段先"


def line_candidates(line_id, text, parse):
    """1 行 → (直接の候補, 一段先の候補)。"""
    table = O.word_table(parse(text))
    direct, step = [], []
    for p in N.note(line_id, text, parse)["述語"]:
        for x in p["名詞"]:
            direct.append(dict(句=x["句"], 述語=p["原形"], 係り方=x["係り方"], 助詞=x["助詞"], 行=int(line_id), 経路=DIRECT))
            for r in table:
                if r["UPOS"] in W.NOUNS and r["係り先の位置"] == x["位置"] and r["位置"] != x["位置"] and r["依存ラベル"] != "compound":
                    step.append(dict(句=Y.phrase(table, r["位置"]), 述語=p["原形"], 係り方=r["依存ラベル"], 助詞=r["付いた助詞"],
                                     行=int(line_id), 経路=ONE, 先=x["句"]))
    return direct, step


def run(spec, parse):
    assert set(spec) == {"対"}, sorted(spec)
    out = []
    for pair in spec["対"]:
        assert set(pair) <= {"名", "行"}, pair
        rows = []
        for i, s in enumerate(pair["行"], 1):
            d, st = line_candidates(i, s, parse)
            rows.append(dict(行=i, 直接のみ=d, 一段追加=d + st, 足された数=len(st)))
        out.append(dict(名=pair.get("名"), 行ごと=rows))
    return dict(版=N.VERSION, 足す段="一段だけ", 対=out)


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
    short = lambda c: "%s←%s(%s・%s・%s%s)" % (c["述語"], c["句"], c["係り方"], "".join(c["助詞"]) if isinstance(c["助詞"], list) else c["助詞"], c["経路"], "・先=" + c["先"] if "先" in c else "")  # noqa: E731
    sys.stdout.buffer.write((json.dumps([dict(名=p["名"], 行ごと=[dict(行=r["行"], 一段追加=[short(c) for c in r["一段追加"]], 足された数=r["足された数"]) for r in p["行ごと"]]) for p in res["対"]], ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
