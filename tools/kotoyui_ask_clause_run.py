"""文全体と節ごとの内容語を、既存の直接・波の近さで比べる（研究担当 #1267、測る側の claude、1 回）。

  python tools/kotoyui_ask_clause_run.py --out 出力.json

問いは 500 節の 2 つ（kotoyui_ask_word_wave_run.Q）。返事は #1255 の②③と、左右を入れ替えた物の 4 文（先に固定）と、
対照の手掛かりなし「ボタンだよ」。対象の名や品名の正解は道具に渡さない。
節の境（手置き）: 文全体を 1 回だけ解析に掛け、表の形が「、」の語の所で語の並びを 2 つに分ける（4 文とも読点は 1 つ）。
  節を別々に解析に掛けないので、替えたのは区切りだけ。読点の無い文は節 1 つ。
単位は内容語（state_text の CONTENT）。演算は直接（K.cos）と波（gram_wave を memory で足し、RC.near、1024 次元）。
返す物: 部分（全文・節 1・節 2）ごとに、内容語、候補ごとの近さと差（缶引く籠）、候補ごとの共通語の数と、
  その候補だけの共通語の数（「両方に名が在る」0 と「どちらにも無い」0 を分ける為）。対で差の符号が逆か（どちらが正しい向きかは書かない。名の正解を渡さない為）。
選ぶ規則・閾値・表の更新は無し。乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49zzzk_text_scene as K  # noqa: E402
import i49zzzp_state_text as ST  # noqa: E402
import i49zzzzz_reread_context as RC  # noqa: E402
import kotoyui_ask_word_wave_run as WW  # noqa: E402

VERSION = "節ごとの内容語の比べ v0"
Q = WW.Q
REPLIES = {"②缶": "缶はボタンで、籠は知らない", "②籠": "籠はボタンで、缶は知らない",
           "③缶": "籠は知らないけど、缶はボタンだよ", "③籠": "缶は知らないけど、籠はボタンだよ",
           "手掛かりなし": "ボタンだよ"}
PAIRS = {"②": ("②缶", "②籠"), "③": ("③缶", "③籠")}
CUT = "、"
SKIP = ("PUNCT", "SYM")


def parts(toks):
    """解析の出力 → {部分の名: [(見出し語, UPOS)]}。表の形が CUT の語で 2 つに分ける。"""
    cut = [i for i, t in enumerate(toks) if t[5] == CUT]
    keep = lambda xs: [(t[1], t[2]) for t in xs if t[2] not in SKIP]  # noqa: E731
    out = {"全文": keep(toks)}
    if cut:
        out["節1"], out["節2"] = keep(toks[:cut[0]]), keep(toks[cut[0] + 1:])
    return out


def content(ws):
    return [l for l, u in ws if u in ST.CONTENT]


def compare(q_items, r_items):
    qw = {k: WW.wave_of(v) for k, v in q_items.items()}
    rw = WW.wave_of(r_items)
    sh = {k: set(v) & set(r_items) for k, v in q_items.items()}
    out = dict(内容語=r_items)
    for op in WW.OPS:
        nr = {k: round(WW.near(op, q_items[k], r_items, qw[k], rw), 6) for k in q_items}
        out[op] = dict(近さ=nr, 差_缶引く籠=round(nr["缶"] - nr["籠"], 6))
    out["共通の数"] = {k: len(v) for k, v in sh.items()}
    out["その候補だけの共通の数"] = {"缶": len(sh["缶"] - sh["籠"]), "籠": len(sh["籠"] - sh["缶"])}
    return out


def run(parse):
    q_items = {k: content(parts(parse(q))["全文"]) for k, q in Q.items()}
    res = dict(版=VERSION, 問い=Q, 問いの内容語=q_items, 切る所=CUT, 例={}, 対={})
    for name, text in REPLIES.items():
        ps = parts(parse(text))
        res["例"][name] = dict(返事=text, 部分={p: compare(q_items, content(ws)) for p, ws in ps.items()})
    for pname, (a, b) in PAIRS.items():
        res["対"][pname] = {}
        for p in [x for x in res["例"][a]["部分"] if x in res["例"][b]["部分"]]:
            res["対"][pname][p] = {}
            for op in WW.OPS:
                da, db = (res["例"][x]["部分"][p][op]["差_缶引く籠"] for x in (a, b))
                res["対"][pname][p][op] = dict(差=[da, db], 符号が逆=(da * db < 0), 両方同じ=(da == db))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as P
    res = run(P.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    w(dict(問いの内容語=res["問いの内容語"]))
    for name, v in res["例"].items():
        for p, y in v["部分"].items():
            w(dict(返事=name, 部分=p, **y))
    w(dict(対=res["対"]))


if __name__ == "__main__":
    main()
