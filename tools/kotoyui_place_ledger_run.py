"""所在の記録の表の読み出し（研究担当 #1071、測る側の claude、開発用）。

  python tools/kotoyui_place_ledger_run.py --out 出力.json

文の理解は通さない。対象の物・出来事の日・出典・訂正の対象の記録 ID を、ここで明示して渡す（手で渡した情報）。
語は記号のまま（物A・入れ物A・鞄）。実際の語は使わない（文を読まないので要らない）。
場合（どれも独立な写し）:
  訂正          R1 記録（物A, 入れ物A, 1日目, 出典 共通の文）→ R2 訂正（物A, 鞄, 1日目, 対象 R1）
  移動          R1 → R2 移動（物A, 入れ物A→鞄, 2日目）
  訂正→3日目戻し  訂正 + R3 移動（鞄→入れ物A, 3日目）
  移動→3日目戻し  移動 + R3 移動（鞄→入れ物A, 3日目）
  訂正・対象なし   R1 → R2 訂正（物A, 鞄, 1日目, 対象なし）
  訂正の流し直し   訂正の 2 行を 2 回渡す
問い: 今、0日目（記録より前）、1日目、2日目、3日目。対照: 訂正→3日目戻し を deny_all=True（全時点の否定の写し）でも読む。
採点の期待（部品へは渡さない）は EXPECT。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_place_ledger as PL  # noqa: E402

VERSION = "所在の記録の表の読み出し v0.1"
R1 = ("record", "R1", "物A", "入れ物A", 1, "共通の文")
COR = ("correct", "R2", "物A", "鞄", 1, "訂正側の文", "R1")
MOV = ("move", "R2", "物A", "入れ物A", "鞄", 2, "移動側の文")
BACK = ("move", "R3", "物A", "鞄", "入れ物A", 3, "3日目の文")
CASES = {
    "訂正": [R1, COR],
    "移動": [R1, MOV],
    "訂正→3日目戻し": [R1, COR, BACK],
    "移動→3日目戻し": [R1, MOV, BACK],
    "訂正・対象なし": [R1, ("correct", "R2", "物A", "鞄", 1, "訂正側の文", None)],
    "訂正の流し直し": [R1, COR, R1, COR],
}
ASK = [("今", None), ("0日目", 0), ("1日目", 1), ("2日目", 2), ("3日目", 3)]
EXPECT = {
    "訂正": {"今": "鞄", "0日目": "不明", "1日目": "鞄", "2日目": "鞄", "3日目": "鞄"},
    "移動": {"今": "鞄", "0日目": "不明", "1日目": "入れ物A", "2日目": "鞄", "3日目": "鞄"},
    "訂正→3日目戻し": {"今": "入れ物A", "0日目": "不明", "1日目": "鞄", "2日目": "鞄", "3日目": "入れ物A"},
    "移動→3日目戻し": {"今": "入れ物A", "0日目": "不明", "1日目": "入れ物A", "2日目": "鞄", "3日目": "入れ物A"},
    "訂正・対象なし": {"今": "未確定", "0日目": "不明", "1日目": "未確定", "2日目": "未確定", "3日目": "未確定"},
    "訂正の流し直し": {"今": "鞄", "0日目": "不明", "1日目": "鞄", "2日目": "鞄", "3日目": "鞄"},
}


def apply(L, step):
    getattr(L, step[0])(*step[1:])


def got(r):
    return r["答え"] if r["結果"] == "確定" else r["結果"]


def run():
    res = dict(版=VERSION, 部品=PL.VERSION, 場合={})
    for c, steps in CASES.items():
        L = PL.PlaceLedger()
        for s in steps:
            apply(L, s)
        rows = []
        for name, d in ASK:
            r = L.at("物A", d)
            rows.append(dict(問い=name, 期待=EXPECT[c][name], 得た=got(r), 一致=got(r) == EXPECT[c][name], **r))
        out = dict(件数=L.count(), 表=[{k: v for k, v in x.items()} for x in L.table()], 問い=rows)
        if c == "訂正→3日目戻し":
            out["対照 全時点の否定"] = [dict(問い=n, 得た=got(L.at("物A", d, deny_all=True)), **L.at("物A", d, deny_all=True)) for n, d in ASK]
        res["場合"][c] = out
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = run()
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, PL.VERSION, sha)).encode("utf-8"))
    for c, v in res["場合"].items():
        o.write((json.dumps(dict(場合=c, 件数=v["件数"], 表=[(x["ID"], x["種類"], x["入れ物"], x["日"], x["状態"]) for x in v["表"]]), ensure_ascii=False) + "\n").encode("utf-8"))
        for r in v["問い"]:
            o.write((json.dumps(dict(場合=c, 問い=r["問い"], 期待=r["期待"], 得た=r["得た"], 一致=r["一致"], 根拠=r["根拠"]), ensure_ascii=False) + "\n").encode("utf-8"))
        for r in v.get("対照 全時点の否定", []):
            o.write((json.dumps(dict(場合=c + "（対照 全時点の否定）", 問い=r["問い"], 得た=r["得た"], 根拠=r["根拠"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
