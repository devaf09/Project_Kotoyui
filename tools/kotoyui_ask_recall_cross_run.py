"""物の名の省略と、同じ日の別の時刻を交差させて、思い出す広さと混ぜない条件を見る（研究担当 #1323、測る側の claude、1 回）。

  python tools/kotoyui_ask_recall_cross_run.py --out 出力.json

本体と保存の形は変えない。初報 1 つ × 後の報 5 つ = 5 組。1 組ごとに独立に 2 文で表を作る。
時刻（朝・夕方）が解析や読みで落ちても、そのまま記録する。読めずに保留に成ったら、足りない欄を書いてそこで止める。
残す物:
  表に残る物・時間: 各行の読みと入り方、表の行。
  完全一致（現行）: 所在の口に、元の物の名（初報の読みの物）と 13日 を渡す。結果と根拠。
  別枠 1（中心の語で広げる）: 番号から原文の解析へ戻り（道具の対応表）、主な動詞に obj で掛かる語を「中心の語」、
    その語に直に掛かる修飾（acl・amod）の見出し語を「付く語」とする。初報と中心の語が同じ行を拾う。
    拾った行ごとに、付く語の関係を観測だけする: 同じ / 片方に無い / 両方に在って違う。決め方には使わない。
    「拾った数」と、「拾った行が 2 つ以上なら未確定と名付けた時の数」を別に出す。
  別枠 2（時の欄。既存だが表への経路には未接続）: 各文の時の欄の出力をそのまま残す。
人が置いた想定: 朝どうしは同じ一回の再報、夕方は同じ品を改めて入れた移動、省略は同じ品、大きいしおりは別物。道具は当否を付けない。
乱数なし。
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
import i49_time_slot as TS  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402

VERSION = "省略と時刻の交差の診断 v0"
DAY = 13
FIRST = "13日の朝、小さいしおりを鞄に入れた。"
LATERS = {
    "朝・小さいしおり": ("13日の朝、小さいしおりを封筒に入れた。", "同じ一回（入れ先は食い違い）"),
    "夕方・小さいしおり": ("13日の夕方、小さいしおりを封筒に入れた。", "移動（別の出来事）"),
    "朝・しおり": ("13日の朝、しおりを封筒に入れた。", "同じ一回（入れ先は食い違い）"),
    "夕方・しおり": ("13日の夕方、しおりを封筒に入れた。", "移動（別の出来事）"),
    "朝・大きいしおり": ("13日の朝、大きいしおりを封筒に入れた。", "別物"),
}
MODS = ("acl", "amod")


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def core(toks):
    """主な動詞に obj で掛かる語（中心の語）と、それに直に掛かる修飾の見出し語。無ければ None。"""
    kids = TS._kids(toks)
    root = next((t for t in toks if t[3] == 0), None)
    if root is None:
        return None
    obj = next((c for c in kids.get(root[0], []) if c[4] == "obj"), None)
    if obj is None:
        return None
    return dict(中心の語=obj[1], 付く語=sorted(c[1] for c in kids.get(obj[0], []) if c[4] in MODS))


def mod_relation(a, b):
    if a == b:
        return "同じ"
    if not a or not b:
        return "片方に無い"
    return "両方に在って違う"


def time_slot(no, toks):
    return json.loads(json.dumps(TS.read_line(no, toks), ensure_ascii=False, default=str))


def one(parse, later):
    lines = [FIRST, later]
    L, rows = T.build(parse, lines, True)
    table = L.table()
    out = dict(文=lines, 読み=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows],
               表の行=[[x["ID"], x["物"], x["入れ物"], x["日"], x["種類"], x["状態"]] for x in table])
    thing = rows[0]["読み"]["物"] if rows else None
    out["照会の物の名"] = thing
    at = L.at(thing, DAY) if thing else dict(結果="照会できない", 答え=None, 根拠=[])
    out["完全一致"] = dict(結果=at["結果"], 答え=at["答え"], 根拠=[list(r) for r in at["根拠"]])
    cores = {"S-%d" % (i + 1): safe(lambda s=s: core(parse(s))) for i, s in enumerate(lines)}     # 別枠: 番号 → 原文の解析
    out["中心の語（別枠）"] = cores
    c1 = cores.get("S-1") or {}
    picked = []
    for x in table:
        c = cores.get(x["ID"]) or {}
        if x["状態"] == "有効" and x["日"] == DAY and c.get("中心の語") is not None and c.get("中心の語") == c1.get("中心の語"):
            picked.append(dict(行=x["ID"], 入れ物=x["入れ物"], 付く語=c.get("付く語"), 付く語の関係=mod_relation(c1.get("付く語"), c.get("付く語"))))
    out["中心の語で拾った行"] = picked
    out["拾った数"] = len(picked)
    out["名付けたとした時"] = "未確定" if len(picked) > 1 else ("確定" if picked else "拾えない")
    out["時の欄（別枠・未接続）"] = [safe(lambda i=i, s=s: time_slot(i + 1, parse(s))) for i, s in enumerate(lines)]
    return out


def run(parse):
    res = dict(版=VERSION, 解析={k: [list(t) for t in parse(v)] for k, v in dict({"初報": FIRST}, **{k: v[0] for k, v in LATERS.items()}).items()}, 組={}, 数え={})
    for name, (later, want) in LATERS.items():
        v = safe(lambda later=later: one(parse, later))
        v["人の想定"] = want
        res["組"][name] = v
    for key, pick in (("表の 2 行目", lambda v: json.dumps((v.get("表の行") or [[None]])[-1][1:], ensure_ascii=False)),
                      ("完全一致", lambda v: json.dumps([v.get("完全一致", {}).get("結果"), v.get("完全一致", {}).get("答え")], ensure_ascii=False)),
                      ("名付けたとした時", lambda v: str(v.get("名付けたとした時")))):
        g = {}
        for name, v in res["組"].items():
            g.setdefault(pick(v), []).append([name, v["人の想定"]])
        res["数え"][key] = dict(種類=len(g), 分かれ方=g, 混ざった想定={k: sorted({w for _, w in x}) for k, x in g.items() if len({w for _, w in x}) > 1})
    res["数え"]["拾った数の合計"] = sum(v.get("拾った数", 0) for v in res["組"].values())
    return res


def lines_of(res):
    out = [dict(数え=res["数え"])]
    for name, v in res["組"].items():
        out.append(dict(組=name, **{k: v.get(k) for k in ("人の想定", "読み", "表の行", "照会の物の名", "完全一致", "中心の語（別枠）", "中心の語で拾った行",
                                                       "拾った数", "名付けたとした時", "止まった") if k in v}))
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
