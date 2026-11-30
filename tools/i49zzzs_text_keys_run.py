"""I49zzzs: 本物の文（表の、作業を言う行）から作った鍵どうしの近さを数える道具（run117。数えるだけ。学びも採点も無い）。

表（I49zzzj の形）と補助表を読み、補助表の「作業ID」が付いた履歴の行を、問いごとに集める。同じ問いの中で、
同じ作業の行どうし・違う作業の行どうしの鍵（文字 2 つ組の波の和の位相）の近さを数える。I49zzzs の「別々」（近さ 0 あたり）と「似せる」（.45〜.55）のどちらに近いかを見る。

python tools/i49zzzs_text_keys_run.py --items 表.tsv --aux 補助表.tsv --out out.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzj_scene as S  # noqa: E402
import i49zzzs_bind_state as M  # noqa: E402

SKIP = ("", "-", S.NONE, "不明")


def groups_of(qs, aux, col="作業ID"):
    out = []
    for q in qs:
        rows = []
        for i, ln in enumerate(q["履歴"], 1):
            name = (aux.get((q["問"], "履歴", i)) or {}).get(col, "") or ""
            if name.strip() not in SKIP:
                rows.append((name.strip(), ln.get("文", "") or ""))
        if rows:
            out.append(rows)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--aux", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    qs, aux = S.read_items(a.items), S.read_aux(a.aux)
    res = dict(表=os.path.basename(a.items))
    for col in ("作業ID", "言及場所"):
        g = groups_of(qs, aux, col)
        res[col] = dict(話の数=len(g), 行の数=sum(len(r) for r in g), 次元ごと=[M.text_key_overlap(g, d) for d in (256, 1024, 4096)])
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
