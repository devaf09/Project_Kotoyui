"""初報を照会元にして、相手の行の番号を渡さずに、拾う所から点ごとの差までを通す（研究担当 #1329、測る側の claude、1 回）。

  python tools/kotoyui_ask_search_to_diff_run.py --out 出力.json

本体と保存の形は変えない。既存の 8 組それぞれに、別の物の文と別日の文を混ぜる（4 行）。この 2 文だけを初報に足す対照（3 行）も流す。計 9 組。
行の並びは組ごとに回す（後の報の位置で当たったように見えない為）。照会元は 1 行目で、番号で抜く（文や値では抜かない。再掲まで消える為）。
引き方は 4 つ: 完全一致／中心の語 × 日を絞らない／絞る（照会元の日と同じ）。現行の所在の口は参考として別に残す。
  完全一致: 表の物の文字列が照会元と同じ行。中心の語: 番号から原文の解析へ戻り（道具の対応。別枠）、中心の語が照会元と同じ行。
拾った行は 3 つの役（後の報／別日／別の物）で数える。役は道具の対応表で、引き方には渡さない。大きいしおり は後の報の側に入れる（同じ物とは決めない）。
拾った行ごとに、点ごとの差（528 節と同じ 6 点・5 値）と原文の句の対を並べる。
戻りの照らし: 差の欄に並べた値が、その番号の表の行と同じ物を指すか（日、先と入れ物、表の物が中心の語を含むか、時の句が表の日の数を含むか）。
関係は名付けない。聞き返しの文も作らない。聞く相手は材料に無い。道具は当否を付けない。乱数なし。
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
import kotoyui_ask_diff_points_run as D  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "拾う所から差までの診断 v0"
FIRST = D.FIRST
OTHER_THING = "13日の朝、薄い手紙を封筒に入れた。"
OTHER_DAY = "12日の朝、小さいしおりを缶に入れた。"
LATERS = dict(D.LATERS)
CONTROL = "2 文だけの対照"
MODES = ("完全一致・絞らない", "完全一致・絞る", "中心の語・絞らない", "中心の語・絞る")
ROLES = ("後の報", "別日", "別の物")


def layout(k, later):
    """1 行目は照会元。残りを組ごとに回す。返すのは (文, 役) の並び。"""
    rest = [(OTHER_THING, "別の物"), (OTHER_DAY, "別日")] + ([(later, "後の報")] if later is not None else [])
    k %= len(rest)
    return [(FIRST, "照会元")] + rest[k:] + rest[:k]


def pick(src, rows):
    """rows: 表の有効な行（照会元を番号で抜いた後）に、中心の語を添えた物。4 つの引き方で拾う番号。"""
    out = {}
    for m in MODES:
        by_core, narrow = m.startswith("中心の語"), m.endswith("絞る")
        out[m] = [r["ID"] for r in rows
                  if ((r.get("中心の語") is not None and r.get("中心の語") == src.get("中心の語")) if by_core else r["物"] == src["物"])
                  and (not narrow or r["日"] == src["日"])]
    return out


def back_check(fr, row):
    """差の欄に並べた値が、その番号の表の行と同じ物を指すか。"""
    return dict(日=fr["日"] == row["日"], 先=fr["先"] == row["入れ物"],
                物が中心の語を含む=bool(fr["中心の語"]) and fr["中心の語"] in (row["物"] or ""),
                時の句が日の数を含む=any(str(row["日"]) in p for p in fr["時の句"]) if fr["時の句"] else None)


def one(parse, k, later):
    lay = layout(k, later)
    lines = [s for s, _ in lay]
    role = {"S-%d" % (i + 1): r for i, (_, r) in enumerate(lay)}                  # 道具の対応表（引き方には渡さない）
    L, built = T.build(parse, lines, True)
    table = L.table()
    out = dict(文=lines, 役=role, 読み=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in built],
               表の行=[[x["ID"], x["物"], x["入れ物"], x["日"], x["種類"], x["状態"]] for x in table])
    fr = {"S-%d" % (i + 1): D.fragments(parse(s), built[i]["読み"] if i < len(built) else {}) for i, s in enumerate(lines)}   # 別枠: 番号 → 原文の解析
    rows = [dict(x, 中心の語=fr.get(x["ID"], {}).get("中心の語")) for x in table if x["状態"] == "有効"]
    src = next((r for r in rows if r["ID"] == "S-1"), None)
    if src is None:
        out["止まった"] = "照会元が表の有効な行に無い"
        return out
    others = [r for r in rows if r["ID"] != "S-1"]                                # 照会元は番号で抜く
    picked = pick(src, others)
    out["拾った行"] = {m: [[i, role.get(i)] for i in ids] for m, ids in picked.items()}
    out["役ごとの数"] = {m: {r: sum(role.get(i) == r for i in ids) for r in ROLES} for m, ids in picked.items()}
    at = L.at(src["物"], src["日"])
    out["現行の口（参考）"] = dict(結果=at["結果"], 答え=at["答え"], 根拠=[list(r) for r in at["根拠"]])
    by = {r["ID"]: r for r in others}
    out["差"] = {}
    for i in picked["中心の語・絞らない"]:                                          # 一番広い引き方で拾った行に差を付ける
        out["差"][i] = dict(役=role.get(i), 差={p: D.diff(fr["S-1"][p], fr[i][p]) for p in D.POINTS},
                           対={p: [fr["S-1"][p], fr[i][p]] for p in D.POINTS}, 戻りの照らし=back_check(fr[i], by[i]),
                           拾った引き方=[m for m in MODES if i in picked[m]])
    return out


def run(parse):
    texts = dict({"初報": FIRST, "別の物": OTHER_THING, "別日": OTHER_DAY}, **{k: v[0] for k, v in LATERS.items()})
    res = dict(版=VERSION, 解析={k: [list(t) for t in parse(v)] for k, v in texts.items()}, 組={}, 数え={})
    for k, (name, (later, want)) in enumerate(list(LATERS.items()) + [(CONTROL, (None, "聞く事は無い"))]):
        v = R.safe(lambda k=k, later=later: one(parse, k, later))
        v["人の想定"] = want
        res["組"][name] = v
    for m in MODES:
        res["数え"][m] = {r: [n for n, v in res["組"].items() if v.get("役ごとの数", {}).get(m, {}).get(r)] for r in ROLES}
    g = {}
    for n, v in res["組"].items():
        g.setdefault(json.dumps([v.get("現行の口（参考）", {}).get("結果"), v.get("現行の口（参考）", {}).get("答え")], ensure_ascii=False), []).append(n)
    res["数え"]["現行の口（参考）"] = g
    checks = [c for v in res["組"].values() for d in v.get("差", {}).values() for c in d["戻りの照らし"].values() if c is not None]
    res["数え"]["戻りの照らし"] = dict(項目=len(checks), 合った=sum(1 for c in checks if c))
    return res


def lines_of(res):
    out = [dict(数え=res["数え"])]
    for name, v in res["組"].items():
        out.append(dict(組=name, **{k: v.get(k) for k in ("人の想定", "役", "読み", "拾った行", "現行の口（参考）", "差", "止まった") if k in v}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
