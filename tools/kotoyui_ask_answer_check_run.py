"""各口の答えに、要求と行の照らしを添えた時に、何に印が立つかを数える（研究担当 #1341、測る側の claude、1 回）。

  python tools/kotoyui_ask_answer_check_run.py --out 出力.json

本体は変えない。534 節の問い 10 個と 536 節の 12 通り、計 22 個 × 口 2 つ = 44。要求は手渡し（533・535 節と同じ値）。
照らす点は 4 つ: 物・先・日（要求の値と行の読み）、時刻（問いの文と行の原文の時の欄から。別枠・道具の対応）。
点の値: 同じ／違う／指定なし（問いが指定しない）／記録に欠け（行に無い）。1 行ごとに比べ、別々の行の部分一致は合算しない。
行の種類: 肯定（実行 真・否定 無し）／否定（否定 在り）／予定（実行 偽・否定 無し）。
対照は 2 つ:
  前: 口が返した根拠の行だけを照らす。
  後: 同じ場面の、使われなかった保留の行も照らす（表の行は足さない）。
印は 3 つ（道具側の決め）:
  印 A（不一致）: 答えが有りの側で、違う点の無い肯定の根拠の行が 1 つも無い。
  印 B（合う否定）: 問いが物を指定していて、照らした行の中に、4 点に違う点が無く物が同じ否定の行が在る。
  印 C（使われていない合う肯定）: 答えが有りの側でなく、照らした行の中に、違う点の無い肯定の行が在る。
別記（印にしない）: 物の指定が無い問いで、違う点の無い否定の行が在る事。違う点の無い予定の行が在る事。
「何も」の範囲は人の推論で補わない。数えは、人が先に固定した期待の側と並べる（採点だけに使う）。印が立つ事と答えが直る事は別。乱数なし。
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
import kotoyui_ask_exist_route_run as XR  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_negation_route_run as NR  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "答えへの照らしの診断 v0"
MOUTHS = ("表から引く口", "参照の口")
MODES = ("前", "後")
POINTS = ("物", "先", "日", "時刻")
SIDE = {"有": "有りの側", "否": "無し", "不明": "どちらでもない"}
# 534 節の問い 10 個の、人の期待の側（533 節の期待の文を 3 つの側に置いた物）
WANT_XR = {"1-1 物だけ": "有", "2-1 先だけ・記録あり": "有", "2-2 先だけ・物の名が不明の保留": "有", "2-3 該当なし": "不明", "3-1 両方・日なし": "不明",
           "3-2 両方・日あり": "不明", "3-3 物だけ": "有", "3-4 先だけ": "有", "4-1 物だけ・朝を問う": "不明", "4-2 先だけ・朝を問う": "不明"}


def items():
    out = []
    for name, (scene, kind, text, vals, _want) in XR.ASKS.items():
        out.append(dict(名="534 節 " + name, 場面の文=XR.SCENES[scene], 問いの文=text, 値=vals, 期待=WANT_XR[name]))
    for sname, lines in NR.SCENES.items():
        for i, (a, (text, vals)) in enumerate(NR.ASKS.items()):
            out.append(dict(名="536 節 場面 %s・%s" % (sname, a), 場面の文=lines, 問いの文=text, 値=vals, 期待=NR.WANT[sname][i]))
    return out


def cmp(req, got):
    if req in (None, "", []):
        return "指定なし"
    if got in (None, "", []):
        return "記録に欠け"
    return "同じ" if req == got else "違う"


def kind_of(read):
    if read.get("否定"):
        return "否定"
    return "肯定" if read.get("実行") else "予定"


def row_facts(rid, x, when):
    r = x["読み"]
    return dict(行=rid, 結果=x["表"]["結果"], 物=r.get("物"), 先=r.get("先"), 日=r.get("日"), 時刻=when, 種類=kind_of(r))


def check(req, row):
    pts = {p: cmp(req[p], row[p]) for p in POINTS}
    return dict(行=row["行"], 種類=row["種類"], 結果=row["結果"], 点=pts, 違う点が無い=all(v != "違う" for v in pts.values()), 行の値={p: row[p] for p in POINTS})


def marks(req, side, checked):
    clean = [c for c in checked if c["違う点が無い"]]
    a = side == "有りの側" and not any(c["種類"] == "肯定" for c in clean)
    b = req["物"] not in (None, "") and any(c["種類"] == "否定" and c["点"]["物"] == "同じ" for c in clean)
    c_ = side != "有りの側" and any(c["種類"] == "肯定" for c in clean)
    notes = []
    if req["物"] in (None, ""):
        notes += ["物の指定が無い問いに、違う点の無い否定の行: %s（物 %s）" % (c["行"], c["行の値"]["物"]) for c in clean if c["種類"] == "否定"]
    notes += ["違う点の無い予定の行: %s" % c["行"] for c in clean if c["種類"] == "予定"]
    return dict(印=[n for n, v in (("A", a), ("B", b), ("C", c_)) if v], 別記=notes)


def one(parse, it, built=None):
    """built = (表, 行) を渡すと、文から表を作り直さずにその表で照らす（559 節。渡さなければ今までと同じ）。"""
    lines = it["場面の文"]
    L, rows = built if built is not None else T.build(parse, lines, True)
    thing, dst, day = it["値"]
    q = dict(欄="有無", 値=dict(物=thing, 先=dst, 日=day))
    req = dict(物=thing, 先=dst, 日=day, 時刻=R.safe(lambda: D.time_points(parse(it["問いの文"]))).get("時刻の語") or [])
    facts = {}
    for i, x in enumerate(rows):
        when = R.safe(lambda i=i: D.time_points(parse(lines[i]))).get("時刻の語") or []          # 別枠: 番号 → 原文の解析
        facts["S-%d" % x["行"]] = row_facts("S-%d" % x["行"], x, when)
    pending = [rid for rid, f in facts.items() if f["結果"] != "記録"]
    both = XR.both(L, rows, q)
    out = dict(問いの文=it["問いの文"], 要求=req, 行=list(facts.values()), 甲段の段=XR.natural(parse, L, rows, it["問いの文"]).get("段"), 期待の側=SIDE[it["期待"]], 口={})
    for m in MOUTHS:
        ans = both[m]
        ev = [i for i in (ans.get("表で合った行") if m == "表から引く口" else ans.get("根拠")) or [] if i in facts]
        v = dict(答え=ans["答え"], 側=ans["側"], 根拠の行=ev, 期待と側が合う=ans["側"] == SIDE[it["期待"]])
        for mode in MODES:
            ids = ev + ([i for i in pending if i not in ev] if mode == "後" else [])
            checked = [check(req, facts[i]) for i in ids]
            v[mode] = dict(照らした行=checked, **marks(req, ans["側"], checked))
        out["口"][m] = v
    return out


def run(parse):
    res = dict(版=VERSION, 問い={}, 数え={})
    for it in items():
        v = R.safe(lambda it=it: one(parse, it))
        v["期待"] = it["期待"]
        res["問い"][it["名"]] = v
    for mode in MODES:
        for m in MOUTHS:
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
    res["数え"]["甲段の段"] = {}
    for name, v in res["問い"].items():
        res["数え"]["甲段の段"].setdefault(str(v.get("甲段の段")), []).append(name)
    return res


def lines_of(res):
    out = [dict(数え=res["数え"])]
    for name, v in res["問い"].items():
        if "口" not in v:
            out.append(dict(問い=name, 止まった=v.get("止まった")))
            continue
        out.append(dict(問い=name, 期待=v["期待"], 要求=v["要求"], 行=v["行"]))
        for m, x in v["口"].items():
            out.append(dict(問い=name, 口=m, 答え=x["答え"], 根拠の行=x["根拠の行"], 期待と側が合う=x["期待と側が合う"],
                            前=dict(印=x["前"]["印"], 別記=x["前"]["別記"], 点=[[c["行"], c["種類"], c["点"]] for c in x["前"]["照らした行"]]),
                            後=dict(印=x["後"]["印"], 別記=x["後"]["別記"], 点=[[c["行"], c["種類"], c["点"]] for c in x["後"]["照らした行"]])))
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
