"""537 節の印を変えずに、欠け・予定・別の先・別の日・否定の独立した開発例で反証を試す（研究担当 #1344、測る側の claude、1 回）。

  python tools/kotoyui_ask_answer_check2_run.py --out 出力.json

本体も、537 節の印の決めも変えない（kotoyui_ask_answer_check_run の one をそのまま使う）。
独立した場面 8 つ（どれも 1 文）× 問い 2 つ = 16 通り × 口 2 つ = 32。要求は手渡し。欠けを他の文で補わない。
研究担当の指定の語のうち 3 つは照合の語に当たるので、物・入れ物 2 つを替えた（帽子・鉢・籠）。読みの結果は替えた語での物。
足して残す物: 場面の文と問いの解析の行、照らしを通った「記録に欠け」の点の数と予定の行の数、照らしに 1 度も掛からなかった場面。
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
import kotoyui_ask_answer_check_run as AC  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "答えへの照らしの反証の診断 v0"
DAY = 15
THING, DST, DST2 = "帽子", "鉢", "籠"
ASKS = (("問い 1", "15日の朝、鉢に何か入れましたか？", (None, DST, DAY)), ("問い 2", "15日の朝、帽子を鉢に入れましたか？", (THING, DST, DAY)))
# 場面: (文, 期待（問い 1, 問い 2）)
SCENES = {
    "1 揃い": ("15日の朝、帽子を鉢に入れた。", ("有", "有")),
    "2 時刻なし": ("15日、帽子を鉢に入れた。", ("不明", "不明")),
    "3 先なし": ("15日の朝、帽子を入れた。", ("不明", "不明")),
    "4 物なし": ("15日の朝、鉢に入れた。", ("有", "不明")),
    "5 予定": ("15日の朝、帽子を鉢に入れる予定だ。", ("不明", "不明")),
    "6 別の先": ("15日の朝、帽子を籠に入れた。", ("不明", "不明")),
    "7 別の日": ("14日の朝、帽子を鉢に入れた。", ("不明", "不明")),
    "8 否定": ("15日の朝、帽子を鉢に入れなかった。", ("不明", "否")),
}


def items():
    return [dict(名="場面 %s・%s" % (s, a), 場面=s, 場面の文=[line], 問いの文=text, 値=vals, 期待=want[i])
            for s, (line, want) in SCENES.items() for i, (a, text, vals) in enumerate(ASKS)]


def passed(v):
    """照らしを通った「記録に欠け」の点と、予定の行（後の照らしで数える）。"""
    lack, plan = [], []
    for m, x in v.get("口", {}).items():
        for c in x["後"]["照らした行"]:
            lack += [[m, c["行"], p] for p, val in c["点"].items() if val == "記録に欠け"]
            if c["種類"] == "予定":
                plan.append([m, c["行"]])
    return dict(記録に欠け=lack, 予定の行=plan)


def run(parse):
    res = dict(版=VERSION, 照らしの版=AC.VERSION, 解析=dict(場面={s: [list(t) for t in parse(line)] for s, (line, _) in SCENES.items()},
                                                    問い={a: [list(t) for t in parse(text)] for a, text, _ in ASKS}), 問い={}, 数え={})
    for it in items():
        v = R.safe(lambda it=it: AC.one(parse, it))
        v["期待"] = it["期待"]
        v["場面"] = it["場面"]
        if "口" in v:
            v["通った物"] = passed(v)
        res["問い"][it["名"]] = v
    for mode in AC.MODES:
        for m in AC.MOUTHS:
            c = dict(誤答に印=[], 誤答で印なし=[], 正答に印=[], 正答で印なし=0, 別記の在る物=[])
            for name, v in res["問い"].items():
                x = v.get("口", {}).get(m)
                if x is None:
                    continue
                mk = x[mode]["印"]
                if x["期待と側が合う"]:
                    if mk:
                        c["正答に印"].append([name, mk])
                    else:
                        c["正答で印なし"] += 1
                else:
                    (c["誤答に印"] if mk else c["誤答で印なし"]).append([name, mk] if mk else name)
                if x[mode]["別記"]:
                    c["別記の在る物"].append(name)
            res["数え"]["%s・%s" % (mode, m)] = c
    ok = [v for v in res["問い"].values() if "口" in v]
    res["数え"]["通った記録に欠けの点"] = sum(len(v["通った物"]["記録に欠け"]) for v in ok)
    res["数え"]["通った予定の行"] = sum(len(v["通った物"]["予定の行"]) for v in ok)
    res["数え"]["照らしに 1 度も掛からなかった場面"] = sorted({v["場面"] for v in ok} - {v["場面"] for v in ok for x in v["口"].values() if x["後"]["照らした行"]})
    res["数え"]["甲段の段"] = {}
    for name, v in res["問い"].items():
        res["数え"]["甲段の段"].setdefault(str(v.get("甲段の段")), []).append(name)
    return res


def lines_of(res):
    return AC.lines_of(res)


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
