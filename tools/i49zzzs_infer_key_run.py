"""I49zzzs 段 3: 作業の鍵を本文から推定する形を、表（I49zzzj の形）と補助表で数える道具。読み方は `intervention/i49zzzs_infer_key.py` の頭に書いた。

python tools/i49zzzs_infer_key_run.py --items 表.tsv --aux 補助表.tsv --out out.json [--conllu 表の conllu（I49zzzl の「語に切る」の出力）] [--content content_boards.json] [--dims 1024] [--picks 6]
--conllu が無ければ文字の鍵 2 通りだけ。--content が無ければ属性は数えない。出すのは数と、問いの名前・行の番号だけ（文や語は出さない）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "intervention")]

import i49zzzj_scene as S  # noqa: E402
import i49zzzl_word_scene as L  # noqa: E402
import i49zzzs_infer_key as K  # noqa: E402
from i49zzzt_tree_run import golden  # noqa: E402

SKIP = ("", "-", S.NONE, "不明")


def stories_of(qs, aux, toks=None):
    """→ (話の並び, 話ごとの (問, [行の番号]))。作業ID と 作業の状態 の両方が付いた履歴の行だけ。"""
    out, ids = [], []
    for q in qs:
        rows, nums = [], []
        for i, ln in enumerate(q["履歴"], 1):
            a = aux.get((q["問"], "履歴", i)) or {}
            task, state = (a.get("作業ID") or "").strip(), (a.get("作業の状態") or "").strip()
            if task not in SKIP and state not in SKIP:
                rows.append({"作業": task, "状態": state, "文": ln.get("文", "") or "", "語": (toks or {}).get(L.sent_id(q["問"], "履歴", i), [])})
                nums.append(i)
        if len(rows) > 1:
            out.append(rows)
            ids.append((q["問"], nums))
    return out, ids


def run(stories, ids, kinds, dims=1024, attr_of=None, picks=6):
    res = dict(話の数=len(stories), 行の数=sum(len(s) for s in stories), 次元=dims, 状態の種類=len({r["状態"] for s in stories for r in s}), 鍵ごと=[K.measure(stories, k, dims, attr_of) for k in kinds])
    det = {k: K.measure(stories, k, dims, attr_of, detail=True) for k in kinds}
    re = [n for n, r in enumerate(det[kinds[0]]) if r["re"]]
    res["例"] = [dict(問=ids[det[kinds[0]][n]["話"]][0], 行=ids[det[kinds[0]][n]["話"]][1][det[kinds[0]][n]["i"]],
                    一番近い前の行={k: ids[det[k][n]["話"]][1][det[k][n]["nn"]] for k in kinds}, 同じ作業か={k: bool(det[k][n]["hit"]) for k in kinds}) for n in (re[j] for j in golden(len(re), picks))]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--aux", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--dims", type=int, default=1024)
    ap.add_argument("--picks", type=int, default=6)
    a = ap.parse_args()
    toks = L.read_conllu(a.conllu) if a.conllu else None
    attr_of = None
    if a.content:
        import i49m_attr_base as AB
        attr_of = AB.AttrBase(json.load(open(a.content, encoding="utf-8"))).of
    kinds = [k for k in K.KINDS if (k.startswith("文字") or toks is not None) and ("属性" not in k or attr_of is not None)]
    stories, ids = stories_of(S.read_items(a.items), S.read_aux(a.aux), toks)
    res = dict(表=os.path.basename(a.items), **run(stories, ids, kinds, a.dims, attr_of, a.picks))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
