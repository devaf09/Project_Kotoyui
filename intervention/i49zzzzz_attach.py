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


# ---- 続き（研究担当の指定 = 掲示板 #170）: どちらの用件にしか通じない手掛かりが、照会に実際に出ていたか ----
# 各用件に、同じ人・物の独立した短い記録をもう 1 つ用意する（追加の情報の手間: 用件ごとに 1 件）。
# 候補固有の手掛かり = その用件の 2 つの発話（元の問い・もう 1 つの記録）の両方に在り、他方の用件の 2 つの発話のどちらにも無い文字の二つ組。
# 照会（後報を受けた時の問い）に片側だけの手掛かりが在れば その用件、両側か どちらにも無ければ 未確認。固有語の手書きの表・件ごとの例外は使わない。
METHODS2 = ("問いの波だけ", "文字の二つ組だけ", "固有の手掛かりだけ")
KINDS = ("明示", "言い換え", "名指しなし", "両方に言及して一方を尋ねる")


def world2():
    """→ [dict(ID, 組, 照会の種類, 記録={名: (元の問い, もう 1 つの記録)}, 照会, 正しい記録)]。作り物。"""
    sets = [
        ("台車", {"搬入": ("午前の搬入で、台車は使った？", "午前の搬入は、台車二台で運んだ。"), "返却": ("午後の返却で、台車は戻せた？", "午後の返却は、台車を倉庫へ。")},
         {"明示": {"搬入": "午前の搬入の件、どうなった？", "返却": "午後の返却の件、どうなった？"},
          "言い換え": {"搬入": "朝のうちの運び込み、どうなった？", "返却": "夕方の戻し、どうなった？"},
          "名指しなし": {"搬入": "あの件、どうなった？", "返却": "あの件、どうなった？"},
          "両方に言及して一方を尋ねる": {"搬入": "午後の返却は聞いたけど、午前の搬入はどうなった？", "返却": "午前の搬入は聞いたけど、午後の返却はどうなった？"}}),
        ("書類", {"申請": ("書類の申請、出してくれた？", "申請の書類は窓口で受け取った。"), "取消": ("書類の取り消し、頼めた？", "取り消しの書類は、明日出す。")},
         {"明示": {"申請": "申請の方、どうだった？", "取消": "取り消しの方、どうだった？"},
          "言い換え": {"申請": "届け出の方、どうだった？", "取消": "キャンセルの方、どうだった？"},
          "名指しなし": {"申請": "あの件、どうだった？", "取消": "あの件、どうだった？"},
          "両方に言及して一方を尋ねる": {"申請": "取り消しは済んだけど、申請はどうだった？", "取消": "申請は済んだけど、取り消しはどうだった？"}}),
        ("鍵", {"朝": ("朝の見回りで、鍵は確かめた？", "朝の見回りは、裏口から。"), "夜": ("夜の見回りで、鍵は掛けた？", "夜の見回りは、表から回る。")},
         {"明示": {"朝": "朝の見回り、どうだった？", "夜": "夜の見回り、どうだった？"},
          "言い換え": {"朝": "早い時間の巡回、どうだった？", "夜": "遅い時間の巡回、どうだった？"},
          "名指しなし": {"朝": "見回り、どうだった？", "夜": "見回り、どうだった？"},
          "両方に言及して一方を尋ねる": {"朝": "夜の見回りは聞いたけど、朝の見回りは？", "夜": "朝の見回りは聞いたけど、夜の見回りは？"}}),
    ]
    rows = []
    for obj, recs, qs in sets:
        for kind, by in qs.items():
            for n, q in by.items():
                rows.append(dict(ID=f"{obj}_{kind}_{n}", 組=obj, 照会の種類=kind, 記録=recs, 照会=q, 正しい記録=n))
    # 反例: 窓口の定型句（「お疲れさまです」）が偶然片方の用件の記録にだけ繰り返される。照会は名指しなし。
    recs = {"受付": ("お疲れさまです、受付の札は出した？", "お疲れさまです、受付は済みました。"), "片付け": ("札の片付け、終わった？", "片付けは札から始める。")}
    for n in recs:
        rows.append(dict(ID=f"定型句の反例_{n}", 組="定型句の反例", 照会の種類="名指しなし", 記録=recs, 照会="お疲れさまです、あの件どうなった？", 正しい記録=n))
    return rows


def unique_cues(recs):
    """→ {用件: 固有の文字の二つ組の集合}。"""
    names = list(recs)
    out = {}
    for n in names:
        mine = C.grams(recs[n][0]) & C.grams(recs[n][1])
        other = set()
        for m in names:
            if m != n:
                other |= C.grams(recs[m][0]) | C.grams(recs[m][1])
        out[n] = mine - other
    return out


def attach2(row, method):
    """→ (付けた記録 か None, 根拠)。根拠 = 点 か 照会に出た固有の手掛かり（文字列と出典の用件）。"""
    names = list(row["記録"])
    if method == METHODS2[2]:
        cues = unique_cues(row["記録"])
        g = C.grams(row["照会"])
        hit = {n: sorted(cues[n] & g) for n in names}
        on = [n for n in names if hit[n]]
        return (on[0] if len(on) == 1 else None), hit
    if method == METHODS2[0]:
        q = C.wave(row["照会"])
        sc = {n: round(C.near(C.wave(row["記録"][n][0]), q), 4) for n in names}
        far = lambda v: False
    else:
        g = C.grams(row["照会"])
        sc = {n: len(C.grams(row["記録"][n][0]) & g) for n in names}
        far = lambda v: v == 0
    top = max(sc.values())
    hit = [n for n, v in sc.items() if v == top]
    return (hit[0] if len(hit) == 1 and not far(top) else None), sc


def measure2():
    rows = world2()
    out = {}
    for m in METHODS2:
        groups, per = {}, {}
        for r in rows:
            got, why = attach2(r, m)
            key = "定型句の反例" if r["組"] == "定型句の反例" else r["照会の種類"]
            g = groups.setdefault(key, dict(正しく付けた=0, 別件へ付けた=0, 未確認=0, 行=0))
            g["行"] += 1
            if got is None:
                g["未確認"] += 1
            elif got == r["正しい記録"]:
                g["正しく付けた"] += 1
            else:
                g["別件へ付けた"] += 1
            per[r["ID"]] = dict(付けた=got, 正しい=r["正しい記録"], 根拠=why)
        out[m] = dict(群ごと=groups, 行ごと=per)
    out["固有の手掛かり"] = {grp: {n: sorted(v) for n, v in unique_cues(recs).items()} for grp, recs in {r["組"]: r["記録"] for r in rows}.items()}
    out["追加の情報の手間"] = "用件ごとに独立した短い記録 1 件（4 組 × 2 用件 = 8 件）"
    return out
