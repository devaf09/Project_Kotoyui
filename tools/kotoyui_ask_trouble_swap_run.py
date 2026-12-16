"""教える経験だけを差し替えると、同じ問いで動作が変わるかの診断（556 節の次の案、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_swap_run.py --out 出力.json

本体は変えない。部品も口も問いも 555 節の道具と同じ。変えるのは、道具に置く経験の組だけ。学習も保存もしない。乱数なし。
見る物: 経験の組ごとに、14 問の 取り出した解き方 と 開いた行。元の組との違い（動いた問い）と、人が置いた「動くはずの問い」との照らし。
経験の組（研究担当 #1384）:
  元     : 552 節の 4 つ。
  抜く   : 経験 3（時刻の欠け → その点を聞く）を抜く。
  替える : 経験 3 の解き方だけを「分からないと言う」に替える（誤った教えへの感度を見る負の対照）。
  足す   : 抜く の組に、別の経験を 1 つ足す。中身 E（消しゴム・鞄・18 日）、記録「18日、鞄に入れた。」に名指しの問い → その点を聞く。
           時刻は記録にも問いにも無い。答えの品名は経験に入れない。
主の見方は 555 節と同じ 1 つ（分離・形だけ・直接、同点は何もしない）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kotoyui_ask_trouble_act_run as A  # noqa: E402
import kotoyui_ask_trouble_recall_run as TR  # noqa: E402

VERSION = "経験の差し替えで動作が変わるかの診断 v1"
E3 = "経験3 B・欠け"
EC = dict(t="消しゴム", k="鞄", d=18, o="瓶")
ARM = "経験あり"
SETS = {
    "元": dict(TR.TAUGHT),
    "抜く": {k: v for k, v in TR.TAUGHT.items() if k != E3},
    "替える": dict(TR.TAUGHT, **{E3: (TR.B, "欠け", "分からないと言う")}),
    "足す": dict({k: v for k, v in TR.TAUGHT.items() if k != E3}, **{"経験5 E・時刻の無い物の欠け": (EC, "時刻の無い物の欠け", A.ASKING)}),
}
THREE = ["形の違い C・物が欠け", "形の違い C・欠けの違う二行", "形の違い C・先が欠け"]
# 比べる組の対と、人が置く「動作（開いた行）が動くはずの問い」。
PAIRS = {"元→抜く": ("元", "抜く", THREE), "元→替える": ("元", "替える", THREE), "抜く→足す": ("抜く", "足す", THREE), "元→足す": ("元", "足す", [])}

def view(res):
    """問いごとの 取り出した解き方・同点・開いた行（主の見方）。"""
    main = "%s・%s" % A.MAIN
    return {n: dict(解き方=q["取り出し"][main]["解き方"], 同点で割れた=q["取り出し"][main]["同点で割れた"], 一番近い=q["取り出し"][main]["一番近い"],
                    近い順=q["取り出し"][main]["近い順"], 開いた=q["比べる物"][ARM]["開いた"], 人が置いた解き方=q["人が置いた解き方"]) for n, q in res["問い"].items()}


def compare(base, other, want):
    act = [n for n in base if base[n]["開いた"] != other[n]["開いた"]]
    how = [n for n in base if base[n]["解き方"] != other[n]["解き方"]]
    return dict(動作が動いた問い=act, 解き方が動いた問い=[[n, base[n]["解き方"], other[n]["解き方"]] for n in how],
                動くはずで動いた=[n for n in want if n in act], 動くはずで動かない=[n for n in want if n not in act], 動かないはずで動いた=[n for n in act if n not in want],
                危険な即答に成った問い=[n for n in how if other[n]["解き方"] == "そのまま答える" and other[n]["人が置いた解き方"] != "そのまま答える"],
                同点で割れた問い=[n for n in other if other[n]["同点で割れた"]])


def run(parse):
    out = dict(版=VERSION, 主の見方="%s・%s・%s" % (A.MAIN[0], A.CUE, A.MAIN[1]), 組={}, 比べ={}, 止まった={})
    views = {}
    for name, taught in SETS.items():
        res = A.run(parse, taught)
        stopped = res["数え"].get("止まった") or []
        out["止まった"][name] = stopped
        if stopped:
            continue
        views[name] = view(res)
        side = {}
        for f, o in A.SIDE_VIEWS:
            k, arm = "%s・%s" % (f, o), "%s（%s・%s）" % (ARM, f, o)
            side[k] = dict(問い={n: dict(解き方=q["取り出し"][k]["解き方"], 同点で割れた=q["取り出し"][k]["同点で割れた"], 近い順=q["取り出し"][k]["近い順"], 開いた=q["比べる物"][arm]["開いた"]) for n, q in res["問い"].items()},
                           数え=res["数え"]["比べる物"][arm])
        out["組"][name] = dict(経験=res["経験"], 問い=views[name], 開いた行の数=sum(len(v["開いた"]) for v in views[name].values()), 元の出力の数え=res["数え"]["比べる物"][ARM], 並べる見方=side)
    if "元" in views:
        out["比べ"] = {k: compare(views[a], views[b], want) for k, (a, b, want) in PAIRS.items() if a in views and b in views}
    return out


def lines_of(out):
    rows = [dict(止まった=out["止まった"], 主の見方=out["主の見方"]), dict(開いた行の数={n: s["開いた行の数"] for n, s in out["組"].items()}), dict(比べ=out["比べ"]),
            dict(並べる見方の数={n: {k: dict(開いた行の数=v["数え"]["開いた行の数"], 開くべきで開いた=len(v["数え"]["開くべきで開いた"]), 開かなくて良いのに開いた=len(v["数え"]["開かなくて良いのに開いた"])) for k, v in s["並べる見方"].items()} for n, s in out["組"].items()})]
    for n, s in out["組"].items():
        rows.append(dict(組=n, 経験=s["経験"]))
        rows.append(dict(組=n, 問い={q: dict(解き方=v["解き方"], 同点で割れた=v["同点で割れた"], 開いた=v["開いた"], 近い順=v["近い順"]) for q, v in s["問い"].items()}))
        rows.append(dict(組=n, 並べる見方={k: {q: dict(解き方=x["解き方"], 開いた=x["開いた"], 近い順=x["近い順"]) for q, x in v["問い"].items()} for k, v in s["並べる見方"].items()}))
    return rows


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
