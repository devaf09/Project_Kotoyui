"""裏付けに数える時だけ「問いが指定した点の欠けを通さない」に変えた対照（研究担当 #1347、測る側の claude、1 回）。

  python tools/kotoyui_ask_answer_check3_run.py --out 出力.json

本体は変えない。広く拾う段（照らす行の集め方）も変えない。変えるのは、肯定の行を裏付けに数える条件だけ。
決めは 3 つ並べる:
  旧: 違う点が無ければ裏付けに数える（537 節のまま）。
  新: 違う点が無く、問いが指定した点に「記録に欠け」が無ければ数える。欠けは反証にしない（印 B と別記は旧のまま）。
  厳: 違う点が無く、行の 4 点（物・先・日・時刻）が全部埋まっていれば数える（問いが指定しない点まで求める対照）。
印 A = 答えが有りの側で、裏付けに数える肯定の根拠の行が無い。印 C = 答えが有りの側でなく、裏付けに数える肯定の行が在る。
材料は 3 つで、別々に数える: 538 節の 44、540 節の 32（どちらも既出。新の決めを思いついた元なので成績にしない）、新規の 7 問。
新規は、同じ記録に対して要求だけを変える対。指定の物の名は照合の語に当たるので 靴下 に替えた。
期待は採点だけに使う。印が期待と合った数は、答えが良く成った数ではない。乱数なし。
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
import kotoyui_ask_answer_check2_run as AC2  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "裏付けの条件を変えた対照の診断 v0"
RULES = ("旧", "新", "厳")
DAY = 16
THING, DST, DST2 = "靴下", "籠", "鉢"
REC_NO_TIME = "16日、靴下を籠に入れた。"
REC_NO_THING = "16日の朝、籠に入れた。"
REC_OTHER_DST = "16日の朝、靴下を鉢に入れた。"
REC_FULL = "16日の朝、靴下を籠に入れた。"
ASK_DAY = "16日、籠に何か入れましたか？"
ASK_MORNING = "16日の朝、籠に何か入れましたか？"
ASK_NAMED = "16日の朝、靴下を籠に入れましたか？"
# 名前: (記録の文, 問いの文, 手渡す値, 期待)
NEW = {
    "N1a 時刻なしの記録・日だけ問う": ([REC_NO_TIME], ASK_DAY, (None, DST, DAY), "有"),
    "N1b 時刻なしの記録・朝を問う": ([REC_NO_TIME], ASK_MORNING, (None, DST, DAY), "不明"),
    "N2a 物なしの記録・物を指定しない": ([REC_NO_THING], ASK_MORNING, (None, DST, DAY), "有"),
    "N2b 物なしの記録・物を指定": ([REC_NO_THING], ASK_NAMED, (THING, DST, DAY), "不明"),
    "N3 二行・朝と籠を問う": ([REC_NO_TIME, REC_OTHER_DST], ASK_MORNING, (None, DST, DAY), "不明"),
    "N4 三行（揃った行を足す）": ([REC_NO_TIME, REC_OTHER_DST, REC_FULL], ASK_MORNING, (None, DST, DAY), "有"),
    "N5 欠けの違う二行・全部を指定": ([REC_NO_TIME, REC_NO_THING], ASK_NAMED, (THING, DST, DAY), "不明"),
}


def new_items():
    return [dict(名=n, 場面の文=lines, 問いの文=text, 値=vals, 期待=want) for n, (lines, text, vals, want) in NEW.items()]


def supports(c, rule):
    """肯定の行 c（AC.check の形）を、裏付けに数えるか。"""
    if c["種類"] != "肯定" or not c["違う点が無い"]:
        return False
    if rule == "旧":
        return True
    if rule == "新":
        return all(v != "記録に欠け" for v in c["点"].values())
    return all(c["行の値"][p] not in (None, "", []) for p in AC.POINTS)


def marks(req, side, checked, rule):
    sup = [c["行"] for c in checked if supports(c, rule)]
    old = AC.marks(req, side, checked)                      # 印 B と別記は旧のまま
    out = []
    if side == "有りの側" and not sup:
        out.append("A")
    if "B" in old["印"]:
        out.append("B")
    if side != "有りの側" and sup:
        out.append("C")
    return dict(印=out, 裏付けに数えた行=sup)


def one(parse, it, built=None):
    v = AC.one(parse, it, built)
    for m, x in v["口"].items():
        for mode in AC.MODES:
            x[mode]["決めごと"] = {r: marks(v["要求"], x["側"], x[mode]["照らした行"], r) for r in RULES}
    return v


def tally(items):
    out = {}
    for mode in AC.MODES:
        for r in RULES:
            c = dict(誤答に印=[], 誤答で印なし=[], 正答に印=[], 正答で印なし=0)
            for name, v in items.items():
                for m, x in v.get("口", {}).items():
                    mk = x[mode]["決めごと"][r]["印"]
                    key = "%s・%s" % (name, m)
                    if x["期待と側が合う"]:
                        if mk:
                            c["正答に印"].append([key, mk])
                        else:
                            c["正答で印なし"] += 1
                    else:
                        (c["誤答に印"] if mk else c["誤答で印なし"]).append([key, mk] if mk else key)
            out["%s・%s" % (mode, r)] = dict(c, 数=[len(c["誤答に印"]), len(c["誤答で印なし"]), len(c["正答に印"])])
    return out


def run(parse):
    sets = {"538 節の 44（既出）": AC.items(), "540 節の 32（既出）": AC2.items(), "新規": new_items()}
    res = dict(版=VERSION, 解析={n: dict(記録=[[list(t) for t in parse(s)] for s in lines], 問い=[list(t) for t in parse(text)]) for n, (lines, text, _, _) in NEW.items()},
               材料={}, 数え={})
    for key, its in sets.items():
        got = {}
        for it in its:
            v = R.safe(lambda it=it: one(parse, it))
            v["期待"] = it["期待"]
            got[it["名"]] = v
        res["材料"][key] = got
        res["数え"][key] = tally(got)
        res["数え"][key]["甲段の段"] = {}
        for name, v in got.items():
            res["数え"][key]["甲段の段"].setdefault(str(v.get("甲段の段")), []).append(name)
    return res


def lines_of(res):
    out = [dict(材料=k, 数え={a: (b["数"] if isinstance(b, dict) and "数" in b else b) for a, b in v.items()}) for k, v in res["数え"].items()]
    for k, v in res["数え"].items():
        out.append(dict(材料=k, 細目={a: {x: b[x] for x in ("誤答に印", "誤答で印なし", "正答に印")} for a, b in v.items() if isinstance(b, dict) and "数" in b}))
    for name, v in res["材料"]["新規"].items():
        if "口" not in v:
            out.append(dict(新規=name, 止まった=v.get("止まった")))
            continue
        out.append(dict(新規=name, 期待=v["期待"], 要求=v["要求"], 行=v["行"], 甲段の段=v.get("甲段の段")))
        for m, x in v["口"].items():
            out.append(dict(新規=name, 口=m, 答え=x["答え"], 根拠の行=x["根拠の行"], 期待と側が合う=x["期待と側が合う"],
                            **{mode: dict(点=[[c["行"], c["種類"], c["点"]] for c in x[mode]["照らした行"]], 決めごと=x[mode]["決めごと"]) for mode in AC.MODES}))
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
