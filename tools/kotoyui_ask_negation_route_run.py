"""否定の報が在る場面で、「無し」の根拠がどこまで運ばれるかを段ごとに残す（研究担当 #1338、測る側の claude、1 回）。

  python tools/kotoyui_ask_negation_route_run.py --out 出力.json

本体は変えない。独立した場面 6 つ × 問い 2 つ = 12 通り。
残す段: 原文の解析（否定の語・「も」が在るか）→ 行の読み（物・先・日・実行・否定）→ 表に入ったか → 2 つの口の答えと根拠。
  甲段（現行・自然文）: 問いの文を読みに通し、届いた先まで。読めない問いは未対応。
  乙段（別枠・正しい要求の手渡し）: 欄=有無 と 物・先・日 を渡し、表から引く口と参照の口を並べる。
答えは 3 つの側（有りの側／無し／どちらでもない）で数える。記録が無い事は否定の証拠にしない。
人の期待（有・不明・否）は並べるだけで、道具は当否を付けない。乱数なし。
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
import kotoyui_ask_exist_route_run as XR  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "否定の根拠の運ばれ方の診断 v0"
DAY = 13
THING, DST = "小さいしおり", "封筒"
POS = "13日の朝、小さいしおりを封筒に入れた。"
NEG = "13日の朝、小さいしおりを封筒に入れなかった。"
NONE = "13日の朝、封筒に何も入れなかった。"
OTHER = "13日の朝、薄い手紙を封筒に入れた。"
SCENES = {"1 入れた": [POS], "2 名を挙げた否定": [NEG], "3 何も入れなかった": [NONE], "4 別の物を入れた": [OTHER], "5 記録なし": [], "6 名を挙げた否定と別の物": [NEG, OTHER]}
ASKS = {"問い 1": ("13日の朝、封筒に何か入れましたか？", (None, DST, DAY)), "問い 2": ("13日の朝、小さいしおりを封筒に入れましたか？", (THING, DST, DAY))}
# 人の期待（問い 1, 問い 2）
WANT = {"1 入れた": ("有", "有"), "2 名を挙げた否定": ("不明", "否"), "3 何も入れなかった": ("否", "否"), "4 別の物を入れた": ("有", "不明"),
        "5 記録なし": ("不明", "不明"), "6 名を挙げた否定と別の物": ("有", "否")}


def marks(toks):
    """解析の中の、否定の語と「も」。見出し語か表の形で見る。"""
    return dict(否定の語=[[t[0], t[5], t[2], t[4]] for t in toks if t[1] in ("ない", "ぬ") or t[5] in ("ない", "なかっ", "ん", "ず")],
                も=[[t[0], t[3], t[4]] for t in toks if t[5] == "も"])


def scene(parse, lines):
    L, rows = T.build(parse, lines, True)
    out = dict(文=lines, 解析=[[list(t) for t in parse(s)] for s in lines], 解析の印=[marks(parse(s)) for s in lines],
               行=[dict(行=x["行"], 結果=x["表"]["結果"], 足りない=x["表"].get("足りない"), 物=x["読み"]["物"], 先=x["読み"]["先"], 日=x["読み"]["日"],
                       実行=x["読み"].get("実行"), 否定=x["読み"].get("否定")) for x in rows],
               表=[[x["ID"], x["物"], x["入れ物"], x["日"], x["状態"]] for x in L.table()])
    return L, rows, out


def run(parse):
    res = dict(版=VERSION, 問いの文={k: v[0] for k, v in ASKS.items()}, 問いの解析={k: [list(t) for t in parse(v[0])] for k, v in ASKS.items()}, 場面={}, 数え={})
    for name, lines in SCENES.items():
        v = R.safe(lambda lines=lines: scene(parse, lines))
        if isinstance(v, dict):
            res["場面"][name] = dict(v, 人の期待=dict(zip(ASKS, WANT[name])))
            continue
        L, rows, out = v
        out["人の期待"] = dict(zip(ASKS, WANT[name]))
        out["問い"] = {}
        for a, (text, (thing, dst, day)) in ASKS.items():
            q = dict(欄="有無", 値=dict(物=thing, 先=dst, 日=day))
            out["問い"][a] = dict(甲段=XR.natural(parse, L, rows, text), 乙段=dict(渡した要求=q, **XR.both(L, rows, q)))
        res["場面"][name] = out
    for a in ASKS:
        for way in ("表から引く口", "参照の口"):
            g = {}
            for name, v in res["場面"].items():
                g.setdefault(v.get("問い", {}).get(a, {}).get("乙段", {}).get(way, {}).get("側"), []).append(name)
            res["数え"]["%s・%s" % (a, way)] = g
    return res


def lines_of(res):
    out = [dict(数え=res["数え"])]
    for name, v in res["場面"].items():
        out.append(dict(場面=name, **{k: v.get(k) for k in ("解析の印", "行", "表", "人の期待", "止まった") if k in v}))
        for a, x in v.get("問い", {}).items():
            n = x["甲段"]
            out.append(dict(場面=name, 問い=a, 人の期待=v["人の期待"][a], 甲段=dict(段=n.get("段"), 読み=n.get("問いの読み"), 届いた先=n.get("届いた先")),
                            表から引く口=x["乙段"]["表から引く口"], 参照の口=x["乙段"]["参照の口"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
