"""再確認の候補の選び方の比べ（研究担当 #1134、444 節の候補（1）、測る側の claude、開発用、1 回）。部品は変えない。

  python tools/kotoyui_candidate_order_run.py --lines 資料.json --mask 伏せの表.json --out 出力.json

443 節の道具（kotoyui_partial_answer_run）の表と不足の行をそのまま使い、再確認の候補の選び方だけを替える。日付は手渡さない（読めた日だけ）。
  候補の順   行順（関わる不足の行のうち、入力の順で最初の 1 つ）／最新順（読めた日が最も新しい行。日の分かる行を先にし、
             日不明はその後に同じ順位で並べる。同じ日は同じ順位で、最上位の行を全部候補にする）。
  日不明     候補に含む（日不明の行を関わる側に入れる、443 節と同じ）／存在だけ添える（関わる側に入れず「日の分からない記録が在る」と添える）。
  入力の反転 不足の行の行番号は保ち、候補を選ぶ前の並びだけを逆にした場合も、4 条件で並べる。
返事の形は 443 節と同じ（関わる不足が無ければ 回答 か 不明、在れば 最後の確認 か 不明）。
数える物（別々に）: 再確認の候補に正しい根拠の行（採点側の表、日の手渡しは無し）が入ったか、候補なしで古い断定（現行が確定で外れ）が残ったか、
  正しい答えの問いに付いた再確認の候補の件数（「不要」とは決めない。候補は先に原文の再読の対象で、人への質問はその後、と分けて残す）。
候補を当てても、訂正の成功には数えない（再読も質問もしていない）。
手で置いた値: 2 つの順、日不明の 2 つの扱い、同じ順位の決め方、443 節の手で置いた値。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import kotoyui_date_form_variants_run as V  # noqa: E402
import kotoyui_partial_answer_run as A  # noqa: E402
import kotoyui_place_time_position_run as P  # noqa: E402

VERSION = "再確認の候補の選び方 v0.1"
ORDERS = ("行順", "最新順")
UNKNOWN = ("候補に含む", "存在だけ添える")


def choose(L, short, day, order, unknown, reverse=False):
    now = L.at("物A", day)
    ev_day = max((d for _, d in now["根拠"]), default=None) if now["結果"] == "確定" else None
    seq = list(reversed(short)) if reverse else list(short)
    rel, note = [], False
    for s in seq:
        if s["日"] is None:
            if unknown == "候補に含む":
                rel.append(s)
            else:
                note = True
        elif s["日"] <= day and (ev_day is None or s["日"] > ev_day):
            rel.append(s)
    if not rel:
        cand = []
    elif order == "行順":
        cand = [rel[0]]
    else:
        key = lambda s: (1, 0) if s["日"] is None else (0, -s["日"])  # noqa: E731
        top = min(key(s) for s in rel)
        cand = [s for s in rel if key(s) == top]
    if cand:
        form = "最後の確認" if now["結果"] == "確定" else "不明"
    else:
        form = "回答" if now["結果"] == "確定" else "不明"
    return dict(現行=(now["結果"], now["答え"], now["根拠"]), 形=form, 候補の行=[s["行"] for s in cand],
                日の分からない記録が在る=note, 候補の扱い="先に原文の再読、その後に人への質問" if cand else None)


def grade(qs):
    n = dict(正しい根拠の行が候補に入った=0, 外れの問いの数=0, 候補なしで残った古い断定=0, 正しい答えに付いた候補=0)
    for (d, want, ev), q in zip(P.ASK, qs):
        res, got, _ = q["現行"]
        got = got if res == "確定" else "不明"
        q["正"], q["正しい根拠の行"] = want, (ev[0] if ev else None)
        q["正しい根拠の行が候補に"] = bool(ev and ev[0] in q["候補の行"])
        if got != want:
            n["外れの問いの数"] += 1
            n["正しい根拠の行が候補に入った"] += q["正しい根拠の行が候補に"]
            n["候補なしで残った古い断定"] += res == "確定" and not q["候補の行"]
        elif q["候補の行"]:
            n["正しい答えに付いた候補"] += 1
    return n


def run(versions, mask, parse):
    def um(x):
        if isinstance(x, dict):
            return {um(k): um(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [um(v) for v in x]
        if isinstance(x, str):
            for real, s in sorted(mask.items(), key=lambda kv: -len(kv[0])):
                x = x.replace(real, s)
        return x
    front, back, mix = V.pick(versions)
    res = dict(版=VERSION, 部品=[LE.VERSION, A.VERSION], 見分けた版=dict(前=front["id"], 後=back["id"], 混在=mix and mix["id"]), 条件=[])
    for v in (front, back, mix):
        if v is None:
            continue
        for arm, reader in (("既定", LE.read), ("診断", P.diag)):
            L, short, _ = A.build(v, reader, parse, um)
            for rev in (False, True):
                for o in ORDERS:
                    for u in UNKNOWN:
                        qs = [choose(L, short, d, o, u, rev) for d, _, _ in P.ASK]
                        res["条件"].append(dict(版=v["id"], 読み方=arm, 順=o, 日不明=u, 入力の反転=rev, 数え=grade(qs), 問い=qs))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--mask", required=True, help="{元の語: 記号}")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.lines, encoding="utf-8") as f:
        versions = json.load(f)
    with open(a.mask, encoding="utf-8") as f:
        mask = json.load(f)
    import kotoyui_parser as KP
    res = run(versions, mask, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, " / ".join(res["部品"]), sha)).encode("utf-8"))
    w(res["見分けた版"])
    for c in res["条件"]:
        w(dict(版=c["版"], 読み方=c["読み方"], 順=c["順"], 日不明=c["日不明"], 反転=c["入力の反転"], 数え=c["数え"],
               問い=[(q["正"], q["現行"][1], q["形"], q["候補の行"], q["正しい根拠の行"], q["日の分からない記録が在る"]) for q in c["問い"]]))


if __name__ == "__main__":
    main()
