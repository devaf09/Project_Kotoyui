"""I49zzzs 段 3: 作業の鍵を本文から推定する形を、表（I49zzzj の形）と補助表で数える道具。読み方は `intervention/i49zzzs_infer_key.py` の頭に書いた。

python tools/i49zzzs_infer_key_run.py --items 表.tsv --aux 補助表.tsv --out out.json [--conllu 表の conllu（I49zzzl の「語に切る」の出力）] [--content content_boards.json] [--dims 1024] [--picks 6]
候補の行が無い表（履歴だけ）は --history_only を付ける。その表を語に切るのは --items 表.tsv --aux 補助表.tsv --history_only --parse 出す.conllu。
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


def read_history(path):
    """候補の行が無い表（長い履歴だけの題材。研究担当の Q23）を読む。→ 問いの list（履歴だけ）。"""
    import csv
    qs = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if (row.get("役") or "").strip() == "履歴":
                qs.setdefault(row["問"], []).append((int(row["行"]), {"文": (row.get("文") or "").strip()}))
    return [{"問": k, "履歴": [ln for _, ln in sorted(v, key=lambda x: x[0])]} for k, v in qs.items()]


def parse(qs, path):
    """履歴の行を GiNZA で語に切って conllu にする（sent_id は I49zzzl と同じ「問|履歴|行」）。"""
    import spacy
    nlp = spacy.load("ja_ginza")
    ids = [L.sent_id(q["問"], "履歴", i) for q in qs for i in range(1, len(q["履歴"]) + 1)]
    texts = [ln["文"] for q in qs for ln in q["履歴"]]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for sid, doc in zip(ids, nlp.pipe(texts)):
            f.write(f"# sent_id = {sid}\n")
            for i, t in enumerate(doc, 1):
                head = 0 if t.head.i == t.i else t.head.i + 1
                f.write("\t".join([str(i), t.text, t.lemma_, t.pos_, t.tag_, "_", str(head), t.dep_, "_", "_"]) + "\n")
            f.write("\n")
    return len(ids)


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
    ap.add_argument("--out")
    ap.add_argument("--history_only", action="store_true", help="候補の行が無い表（履歴だけ）を読む")
    ap.add_argument("--parse", help="履歴の行を語に切って、この conllu に出す（--history_only の表用）")
    ap.add_argument("--conllu")
    ap.add_argument("--content")
    ap.add_argument("--dims", type=int, default=1024)
    ap.add_argument("--picks", type=int, default=6)
    a = ap.parse_args()
    qs = read_history(a.items) if a.history_only else S.read_items(a.items)
    if a.parse:
        print(json.dumps({"語に切った行": parse(qs, a.parse)}, ensure_ascii=False))
        return
    toks = L.read_conllu(a.conllu) if a.conllu else None
    attr_of = None
    if a.content:
        import i49m_attr_base as AB
        attr_of = AB.AttrBase(json.load(open(a.content, encoding="utf-8"))).of
    kinds = [k for k in K.KINDS if (k.startswith("文字") or toks is not None) and ("属性" not in k or attr_of is not None)]
    stories, ids = stories_of(qs, S.read_aux(a.aux), toks)
    res = dict(表=os.path.basename(a.items), 話ごとの行=[len(s) for s in stories], 話ごとの作業=[len({r['作業'] for r in s}) for s in stories], **run(stories, ids, kinds, a.dims, attr_of, a.picks))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
