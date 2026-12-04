"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #210、固定点 = #211）: 問いの直前の発話で、引く記録が入れ替わるか（147 節、作り物）。

同じ短い問いの前に、別々の記録を指す直前の発話を置く。文は研究担当が別の書き手として書いた評価専用の物で、リポジトリには入れない
（外の JSON を渡す。部品と numbers には札と数だけを残す）。
入力は 9 つだけ（二重に数えない）: 問い単独 1、直前の発話 + 問い 4、直前の発話だけ 4。
「相方の直前発話に交換」は、相方の「直前の発話 + 問い」と同じ入力なので、対の両方向で引く記録が切り替わったかとして数える。
検索は 145 節の S-鍵 と G のまま。直前の発話 + 問い = 2 つの文を続けた 1 つの文。最大が完全に等しく複数なら同点 = 保留。
問い単独は対象を一意に決められないので、首位と同点だけを書き、正誤は付けない。乱数なし。実記憶への更新・語の追加・閾値は無い。
"""
from __future__ import annotations

import json

import i49zzzzz_p0b as P
import i49zzzzz_p0b2 as B2
import i49zzzzz_reread_context as C

CONDS = ("直前の発話 + 問い", "直前の発話だけ")


def _row(m, t, text, target):
    pts = B2.search(m, t, text)
    top = max(pts)
    tops = [c for c, p in zip(t["ids"], pts) if p == top]
    row = dict(点=dict(zip(t["ids"], [float(x) for x in pts])), 首位=tops)
    if target is not None:
        j = B2.judge(t, pts, target)
        row.update(区分={"1 位単独正解": "単独正解", "首位同点": "同点保留", "別記録が単独 1 位": "誤選択"}[j["区分"]], 正解順位=j["正解順位"], 点差=j["点差"])
        g = C.grams(text)
        row["共通の文字二つ組の数"] = {c: len(t["grams"][c] & g) for c in t["ids"]}
    return row


def measure(data):
    """data = dict(問い, 対=[dict(札, 対, 対象, 直前発話)])。→ 札と数だけ。"""
    s, _ = P.questions()
    t = P.tables(s)
    q = data["問い"]
    out = dict(入力の数=1 + 2 * len(data["対"]), 問い単独={m: _row(m, t, q, None) for m in B2.METHODS}, 行={}, 対ごと={})
    for m in B2.METHODS:
        rows = []
        for p in data["対"]:
            for cond, text in ((CONDS[0], p["直前発話"] + q), (CONDS[1], p["直前発話"])):
                rows.append(dict(札=p["札"], 対=p["対"], 対象=p["対象"], 条件=cond, **_row(m, t, text, p["対象"])))
        out["行"][m] = rows
        for pair in dict.fromkeys(p["対"] for p in data["対"]):
            for cond in CONDS:
                sel = [r for r in rows if r["対"] == pair and r["条件"] == cond]
                out["対ごと"][f"{m}・{pair}・{cond}"] = dict(単独正解=sum(r["区分"] == "単独正解" for r in sel), 誤選択=sum(r["区分"] == "誤選択" for r in sel),
                                                       同点保留=sum(r["区分"] == "同点保留" for r in sel), 両方向で切り替わった=all(r["区分"] == "単独正解" for r in sel))
    return out


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
