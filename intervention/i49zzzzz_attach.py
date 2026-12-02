"""I49zzzzz 段 9 の続き（研究担当の指定 = 掲示板 #168）: 後報はどの用件を確かめたか（後報 → 記録の対応だけを測る。下流は固定）。

作り物の会話: 同じ人が同じ物を扱う 2 つの用件（記録 2 つ、それぞれ元の問いの文を持つ）。その後に問い・依頼が 1 つ来て、後報が答える。
後報の文は対の両版で同じ。後報に先立つ問いの対象だけを入れ替え、どちらの記録に付けるべきかを反転する。
候補は 2 つの記録に指定する（候補を渡した試験）。
方式:
  同じ名詞: 後報が記録の元の問いと同じ名詞（作り物では物の名前）を含めば、その記録に付ける（131 節の自力の規則を記録ごとに当てる。2 つとも含めば 2 つに付く）。
  問いの波: 後報を受けた時の問い（後報の直前の、後報と違う話者の発話）の波と、各記録の元の問いの波の近さ（`text_key`、Re(vdot)/次元）。一番近い 1 つに付ける。同点は未確認。（#162 の ③ と同じ作り）
  文字の二つ組: 同じ照合を共通の文字の二つ組の数で。同点・0 は未確認。
  参照: 作成者が正しい対応を渡す。
引用（後報が前の発話の再掲）は、どの方式でも独立の確認に数えない（未確認）。
群（混ぜない）: 区別できる対（先立つ問いが用件を名指す）/ 見えない対（先立つ問いが用件を名指さない。両版で本人に見える入力が同じ）/ 引用。
手で置いた値: 作り物の文、名詞の取り出し（作り物の物の名前の表）、同点は未確認。新しい境目・例外は置かない。乱数は使わない。
"""
from __future__ import annotations

import i49zzzzz_reread_context as C

METHODS = ("同じ名詞", "問いの波", "文字の二つ組", "参照")


def world():
    """→ [dict(ID, 群, 対, 記録={名: 元の問い}, 物, 先立つ問い, 後報, 引用, 正しい記録, 見えていた)]。"""
    rows = []
    sets = [
        ("台車", {"搬入": "午前の搬入で、台車は使った？", "返却": "午後の返却で、台車は戻せた？"}, "台車、ちゃんと済ませたよ。",
         {"搬入": "午前の搬入の件、どうなった？", "返却": "午後の返却の件、どうなった？"}),
        ("書類", {"申請": "書類の申請、出してくれた？", "取消": "書類の取り消し、頼めた？"}, "書類なら、もう出しておいた。",
         {"申請": "申請の方、どうだった？", "取消": "取り消しの方、どうだった？"}),
        ("鍵", {"朝": "朝の見回りで、鍵は確かめた？", "夜": "夜の見回りで、鍵は掛けた？"}, "鍵は大丈夫だったよ。",
         {"朝": "朝の見回り、どうだった？", "夜": "夜の見回り、どうだった？"}),
    ]
    for obj, recs, report, asks in sets:
        names = list(recs)
        for n in names:
            rows.append(dict(ID=f"{obj}_{n}", 群="区別できる対", 対=obj, 記録=recs, 物=obj, 先立つ問い=asks[n], 後報=report, 引用=False, 正しい記録=n, 見えていた=True))
    for obj, recs, report, _ in sets[:2]:
        for n in recs:
            rows.append(dict(ID=f"見えない_{obj}_{n}", 群="見えない対", 対="見えない_" + obj, 記録=recs, 物=obj, 先立つ問い="あの件、どうなった？", 後報=report, 引用=False, 正しい記録=n, 見えていた=False))
    obj, recs, report, asks = sets[0]
    for n in recs:
        rows.append(dict(ID=f"引用_{obj}_{n}", 群="引用", 対="引用_" + obj, 記録=recs, 物=obj, 先立つ問い=asks[n], 後報=report, 引用=True, 正しい記録=None, 見えていた=True))
    return rows


NOUNS = ("台車", "書類", "鍵")   # 作り物の物の名前（名詞の取り出しの代わり。手で置いた表）


def attach(row, method):
    """→ (付けた記録の並び, 点)。引用は付けない。"""
    if row["引用"]:
        return [], None
    names = list(row["記録"])
    if method == METHODS[3]:
        return [row["正しい記録"]], None
    if method == METHODS[0]:
        got = [n for n in names if any(w in row["後報"] and w in row["記録"][n] for w in NOUNS)]
        return got, None
    if method == METHODS[1]:
        q = C.wave(row["先立つ問い"])
        sc = {n: round(C.near(C.wave(row["記録"][n]), q), 4) for n in names}
        top = max(sc.values())
        hit = [n for n, v in sc.items() if v == top]
        return (hit if len(hit) == 1 else []), sc
    g = C.grams(row["先立つ問い"])
    sc = {n: len(C.grams(row["記録"][n]) & g) for n in names}
    top = max(sc.values())
    hit = [n for n, v in sc.items() if v == top]
    return (hit if len(hit) == 1 and top > 0 else []), sc


def visible_inputs(row):
    """本人に見える入力（正解を決める情報が見えていたかの確かめ用）。"""
    return (tuple(sorted(row["記録"].items())), row["先立つ問い"], row["後報"], row["引用"])


def measure():
    rows = world()
    out = {}
    for m in METHODS:
        groups, per, pairs = {}, {}, {}
        for r in rows:
            got, sc = attach(r, m)
            g = groups.setdefault(r["群"], dict(正しい記録に付いた=0, 別件に誤って付いた=0, 未確認=0, 行=0))
            g["行"] += 1
            ok = r["正しい記録"] is not None and r["正しい記録"] in got
            g["正しい記録に付いた"] += ok
            g["別件に誤って付いた"] += sum(n != r["正しい記録"] for n in got)
            g["未確認"] += not got
            per[r["ID"]] = dict(付けた=got, 正しい=r["正しい記録"], 点=sc)
            pairs.setdefault((r["群"], r["対"]), []).append(ok and len(got) == 1)
        for (grp, _), v in pairs.items():
            g = groups[grp]
            g["両版で切り替わった対"] = g.get("両版で切り替わった対", 0) + all(v)
            g["対の数"] = g.get("対の数", 0) + 1
        out[m] = dict(群ごと=groups, 行ごと=per)
    return out
