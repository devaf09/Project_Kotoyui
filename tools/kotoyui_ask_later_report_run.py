"""記録に成った誤りを、後の報との関係で拾えるか（研究担当 #1315、測る側の claude、1 回）。

  python tools/kotoyui_ask_later_report_run.py --out 出力.json

本体は変えない。発話の生成も、新しい規則も足さない。
初報 2 つ（二択「封筒か鞄に」/ 単独「鞄に」）× 後の報 4 つ（ア 同じ日・封筒、イ 同じ日・鞄、ウ 別の日・封筒、エ 同じ日・別の物）= 8 組。
1 組ごとに独立に、初報と後の報の 2 文で表を作る。
残す物: 原文（か の付く語が解析に残るか）、各行の読みと入り方（保留か記録か）、表の行、件数（再提示・取り消し・保留）、
  既存の 2 つの口の答え:
    所在の口（物と日を渡して今の所在。同じ物・同じ日に有効な行が複数なら 未確定）: 13日 と 14日。
    入れ先の要求の口（表から並べて返す。開いた行も）: 13日 と 14日。
  渡す物の名と日は人が置く（手置き）。
数える物: 8 組の既存の出力が何種に分かれるか。人が置いた関係（具体化・食い違い・再報・別日・別物）のうち、同じ出力に混ざる物。
  二択の初報と単独の初報で、同じ後の報の出力が同じか（同じなら、区別は表に残っていない）。
道具は当否を付けない。乱数なし。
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
import kotoyui_ask_question_read_run as Q  # noqa: E402

VERSION = "後の報との関係の診断 v0"
THING, DAYS = "小さいしおり", (13, 14)
FIRSTS = {"二択": "13日に小さいしおりを封筒か鞄に入れた。", "単独": "13日に小さいしおりを鞄に入れた。"}
LATERS = {"ア": "13日に小さいしおりを封筒に入れた。", "イ": "13日に小さいしおりを鞄に入れた。",
          "ウ": "14日に小さいしおりを封筒に入れた。", "エ": "13日に薄い手紙を封筒に入れた。"}
# 人が置いた関係（道具は当否を付けない）
RELATION = {("二択", "ア"): "具体化", ("二択", "イ"): "具体化", ("単独", "ア"): "食い違い", ("単独", "イ"): "再報",
            ("二択", "ウ"): "別日", ("単独", "ウ"): "別日", ("二択", "エ"): "別物", ("単独", "エ"): "別物"}


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def ka_words(toks):
    """助詞 か が case で付く語（品詞を問わない）。"""
    kids = TS._kids(toks)
    return [[t[5], t[2], t[4]] for t in toks if any(c[4] == "case" and c[1] == "か" for c in kids.get(t[0], []))]


def ask_dst(L, rows, day):
    an = Q.answer(L, rows, dict(欄="先", 値=dict(物=THING, 先=None, 日=day)))
    return dict(答え=an["表からの回答"], 開いた=an["開いた"])


def one(parse, first, later):
    L, rows = T.build(parse, [first, later], True)
    out = dict(文=[first, later], かの付く語=[ka_words(parse(first)), ka_words(parse(later))],
               読み=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows],
               表の行=[[x["ID"], x["物"], x["入れ物"], x["日"], x["種類"], x["状態"]] for x in L.table()], 件数=L.count(),
               所在の口={str(d): safe(lambda d=d: {k: v for k, v in L.at(THING, d).items()}) for d in DAYS},
               入れ先の要求の口={str(d): safe(lambda d=d: ask_dst(L, rows, d)) for d in DAYS})
    out["既存の出力の形"] = json.dumps([[x[1:] for x in out["表の行"]], out["所在の口"], out["入れ先の要求の口"]], ensure_ascii=False, sort_keys=True)
    out["所在の口の形"] = json.dumps([[out["所在の口"][str(d)].get(k) for k in ("結果", "答え")] for d in DAYS], ensure_ascii=False)
    return out


def run(parse):
    res = dict(版=VERSION, 解析={k: [list(t) for t in parse(v)] for k, v in {**FIRSTS, **LATERS}.items()}, 組={}, 数え={})
    for (f, la), rel in RELATION.items():
        v = safe(lambda f=f, la=la: one(parse, FIRSTS[f], LATERS[la]))
        v["関係"] = rel
        res["組"]["%s＋%s" % (f, la)] = v
    for key in ("既存の出力の形", "所在の口の形"):
        groups = {}
        for name, v in res["組"].items():
            groups.setdefault(v.get(key, "止まった"), []).append([name, v["関係"]])
        res["数え"][key] = dict(種類=len(groups), 分かれ方=sorted(groups.values()),
                              混ざった関係=sorted(sorted({r for _, r in g}) for g in groups.values() if len({r for _, r in g}) > 1))
    res["数え"]["初報の違いが出力に残る組"] = [la for la in LATERS
                                    if res["組"]["二択＋" + la].get("既存の出力の形") != res["組"]["単独＋" + la].get("既存の出力の形")]
    return res


def lines_of(res):
    out = [dict(数え=res["数え"])]
    for name, v in res["組"].items():
        out.append(dict(組=name, **{k: v.get(k) for k in ("関係", "かの付く語", "読み", "表の行", "件数", "所在の口", "入れ先の要求の口", "止まった") if k in v}))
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
