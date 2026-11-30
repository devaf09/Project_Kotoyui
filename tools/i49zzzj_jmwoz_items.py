"""I49zzzj の表を、人が付けた対話の状態から作る（JMultiWOZ 1.0。未確定の試し。数えだけ）。

run85・86 の表は AI が作った物で、最新の値を見れば当たる作りだった。ここでは、人が話した対話に、人が付けた状態を答えに使う。
材料: JMultiWOZ 1.0（CC BY-SA 4.0、https://github.com/nu-dialogue/jmultiwoz ）。データはリポジトリに入れない。出すのは表と数だけ。
文（発話）は読まない。表の「文」の列は空のまま。話し手の ID（system_name、user_name）も使わない。

席への当てはめ（手で置いた物）:
  行     状態が付いている SYSTEM のターン 1 つを 1 行にする（USER のターンには状態が無い）。
  人物   「-」（この材料には人物の席に当たる物が無い）
  場所   belief_state.general.city
  物     db_result.active_entity.name（無ければ「-」）
  目標   belief_state.general.active_domain
  切れ目 前の行と目標（分野）が違う行
注意: 切れ目を目標の席で決めているので、目標を含む読み方の「切れ目の見分け」は、同じ物を見ているだけで意味が無い。
      意味が有るのは「目標を除く」（場所と物だけで分野の替わり目が見えるか）だけ。

問い（行 t を正解の候補にして、行 1〜t−1 を履歴にする。履歴は 2 行以上）:
  続く・他の対話    行 t は前の行と同じ分野。外れの候補は、他の対話の、違う分野の行。
  続く・前の場面    行 t は前の行と同じ分野。外れの候補は、同じ対話の、前の違う分野の行（もう見た値）。
  戻る・他の対話    行 t は前の行と違う分野で、その分野は履歴に有る（寄り道から戻る）。外れの候補は、他の対話の、履歴に無い分野の行。
  初めての分野に替わる行は、ラベルからは当てようが無いので問いにしない（数だけ出す）。
他の対話の選び方: 対話の並びを黄金比の歩みで飛んで、条件に合う初めの行を使う（乱数は使わない）。

python tools/i49zzzj_jmwoz_items.py --dialogues <dialogues.json> --split_list <split_list.json> --out <表.tsv> --stats <数.json> [--split test]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzj_scene as S  # noqa: E402

PHI = (5 ** 0.5 - 1) / 2
CONDS = ("続く・他の対話", "続く・前の場面", "戻る・他の対話")


def lines(dialogue):
    """対話 1 つ → 行の list（SYSTEM のターンごと。席の値と切れ目）。分野が分からないターンは飛ばす。"""
    out = []
    for t in dialogue.get("turns", []):
        st = t.get("dialogue_state")
        if not st:
            continue
        gen = (st.get("belief_state") or {}).get("general") or {}
        dom = gen.get("active_domain")
        if not dom:
            continue
        ent = (st.get("db_result") or {}).get("active_entity") or {}
        ln = {"人物": S.NONE, "場所": gen.get("city") or S.NONE, "物": ent.get("name") or S.NONE, "目標": dom}
        ln["切れ目"] = bool(out) and out[-1]["目標"] != dom
        out.append(ln)
    return out


def cand(ln):
    return {r: ln[r] for r in S.ROLES}


def other(all_lines, i, avoid):
    """対話 i から黄金比の歩みで飛んで、avoid に無い分野の行を 1 つ返す。無ければ None。"""
    n = len(all_lines)
    for k in range(1, 4 * n + 1):
        j = (i + 1 + int(np.floor(k * PHI * n))) % n
        if j == i:
            continue
        L = all_lines[j]
        for m in range(len(L)):
            ln = L[(k + m) % len(L)]
            if ln["目標"] not in avoid:
                return ln
    return None


def build(names, all_lines):
    """対話の名前と行 → (問いの list, 数)。"""
    qs = []
    st = dict(対話=len(names), 行=0, 切れ目の行=0, 戻る行=0, 初めての分野に替わる行=0, 場面の長さ=[], 対話ごとの分野=[], 物が分かる行=0)
    for i, (name, L) in enumerate(zip(names, all_lines)):
        st["行"] += len(L)
        st["物が分かる行"] += sum(ln["物"] != S.NONE for ln in L)
        st["対話ごとの分野"].append(len({ln["目標"] for ln in L}))
        run = 0
        for t, ln in enumerate(L):
            if ln["切れ目"]:
                st["場面の長さ"].append(run)
                run = 0
                st["切れ目の行"] += 1
                seen = {x["目標"] for x in L[:t]}
                st["戻る行" if ln["目標"] in seen else "初めての分野に替わる行"] += 1
            run += 1
            if t < 2:
                continue
            hist, seen = L[:t], {x["目標"] for x in L[:t]}
            made = []
            if not ln["切れ目"]:
                o = other(all_lines, i, {ln["目標"]})
                if o is not None:
                    made.append((CONDS[0], o))
                old = [x for x in hist if x["目標"] != ln["目標"]]
                if old:
                    made.append((CONDS[1], old[-1]))
            elif ln["目標"] in seen:
                o = other(all_lines, i, seen)
                if o is not None:
                    made.append((CONDS[2], o))
            for c, wrong in made:
                flip = (len(qs) % 2) == 1                     # 正解の位置を A と B で交互にする
                A, B = (cand(wrong), cand(ln)) if flip else (cand(ln), cand(wrong))
                qs.append(dict(問=f"{name}:{t + 1}:{CONDS.index(c)}", 条件=c, 履歴=[dict(x) for x in hist], 候補=dict(A=A, B=B), 正解="B" if flip else "A"))
        if run:
            st["場面の長さ"].append(run)
    ln_ = st.pop("場面の長さ")
    dm = st.pop("対話ごとの分野")
    st["場面の数"] = len(ln_)
    st["場面の長さ"] = dict(最小=int(min(ln_)), 中央=float(np.median(ln_)), 平均=round(float(np.mean(ln_)), 3), 最大=int(max(ln_))) if ln_ else None
    st["分野の数ごとの対話"] = {str(k): dm.count(k) for k in sorted(set(dm))}
    st["条件ごとの問"] = {c: sum(q["条件"] == c for q in qs) for c in CONDS}
    return qs, st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--split_list", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stats", required=True)
    ap.add_argument("--split", default="test")
    a = ap.parse_args()
    D = json.load(open(a.dialogues, encoding="utf-8"))
    ids = json.load(open(a.split_list, encoding="utf-8"))[a.split]
    if isinstance(D, list):
        D = {d["dialogue_name"]: d for d in D}
    names = [n for n in sorted(ids) if n in D]
    all_lines = [lines(D[n]) for n in names]
    qs, st = build(names, all_lines)
    st["区分"] = a.split
    S.write_items(a.out, qs)
    json.dump(st, open(a.stats, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(st, ensure_ascii=False))


if __name__ == "__main__":
    main()
