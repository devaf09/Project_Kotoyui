"""移動の述語の枠: 意向・否定・引用・伝言（研究担当 #1086、測る側の claude、開発用）。部品も入口の規則も変えない。

  python tools/kotoyui_report_frame_run.py --out 出力.json [--words 語.json]

文（物は {物}、人は {人}。実際の語は --words の 物・人。先の場所は「金庫」のまま）:
  S1 完了   「2日目に{物}を金庫へ移しました。」
  S2 意向   「2日目に{物}を金庫へ移そうと思います。」
  S3 否定   「2日目に{物}を金庫へは移しませんでした。」
  S4 引用   「{人}は『2日目に{物}を金庫へ移した』と報告しました。」
  S5 伝言   「司書は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。」
各文で別々に残す:
  解析     語の並び（番号・表層・見出し語・品詞・掛かり先・掛かり方）。
  移す の枠  移す（見出し語）に直接掛かる語（掛かり方ごと）、移す に付く助動詞の見出し語の並び、移す 自身の掛かり先と掛かり方。
  外の述語  根（と根に掛かる nsubj の句 = 誰が述べたか）。根が 移す でなければ、移す から根までの掛かりの道。
  入口      入口から表へ v0.1 の読み（主な述語・実行・物・先・日）。
表: 5 文を、試験側が種類「移動」と ID（R1〜R5）を渡して順に表へ入れた時に、何件が記録に成るか（同じ情報源の二重数えの観測）。
手で置いた値: 例の文、移す の見出し語。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import i49_place_ledger as PL  # noqa: E402
import i49_time_slot as TS  # noqa: E402

VERSION = "移動の述語の枠の読み出し v0.1"
MOVE = "移す"
LINES = {
    "S1": ("完了", "2日目に{物}を金庫へ移しました。"),
    "S2": ("意向", "2日目に{物}を金庫へ移そうと思います。"),
    "S3": ("否定", "2日目に{物}を金庫へは移しませんでした。"),
    "S4": ("引用", "{人}は『2日目に{物}を金庫へ移した』と報告しました。"),
    "S5": ("伝言", "司書は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。"),
}


def run(n, parse):
    sym = {n["物"]: "物A", n["人"]: "人物A"}

    def um(x):
        if not isinstance(x, str):
            return x
        for real, s in sorted(sym.items(), key=lambda kv: -len(kv[0])):
            x = x.replace(real, s)
        return x

    def deep(x):
        if isinstance(x, dict):
            return {k: deep(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [deep(v) for v in x]
        return um(x)
    res = dict(版=VERSION, 部品=[LE.VERSION, PL.VERSION], 文={}, 表=None)
    reads = {}
    for k, (kind, s) in LINES.items():
        toks = parse(s.format(物=n["物"], 人=n["人"]))
        by = {t[0]: t for t in toks}
        kids = TS._kids(toks)
        root = next((t for t in toks if t[3] == 0), None)
        frames = []
        for v in [t for t in toks if t[1] == MOVE]:
            ch = kids.get(v[0], [])
            path, cur = [], v
            while cur is not None and cur[3] != 0:
                head = by.get(cur[3])
                path.append(dict(掛かり方=cur[4], 先=head[1] if head else None))
                cur = head
            frames.append(dict(番号=v[0], 掛かる語=[dict(語=TS._text(c, by, kids), 掛かり方=c[4]) for c in ch if c[4] not in ("aux", "punct", "mark", "case")],
                               助動詞=[c[1] for c in ch if c[4] == "aux"], 印=[c[1] for c in ch if c[4] in ("mark", "case")],
                               自身=dict(掛かり方=v[4], 先=by[v[3]][1] if v[3] in by else None), 根までの道=path))
        who = [TS._text(c, by, kids) for c in kids.get(root[0], []) if c[4] == "nsubj"] if root else []
        r = LE.read(toks)
        reads[k] = r
        res["文"][k] = deep(dict(種類=kind, 解析=[list(t) for t in toks], 移すの枠=frames,
                                外の述語=dict(根=root[1] if root else None, 根の助動詞=[c[1] for c in kids.get(root[0], []) if c[4] == "aux"] if root else [], 誰が=who),
                                入口={f: r[f] for f in ("主な述語", "実行", "物", "元", "先", "日", "日の出所")}))
    L = PL.PlaceLedger()
    steps = []
    for i, k in enumerate(LINES, 1):
        r = reads[k]
        lack = [f for f in ("物", "先", "日") if r[f] in (None, "")] + ([] if r["実行"] else ["実行"])
        if lack:
            steps.append(dict(文=k, 結果="保留", 足りない=lack))
            continue
        L.move("R%d" % i, r["物"], r["元"], r["先"], r["日"], k)
        steps.append(dict(文=k, 結果="記録", ID="R%d" % i))
    res["表"] = deep(dict(段=steps, 件数=L.count(), 表=[(x["ID"], x["物"], x["入れ物"], x["日"], x["出典"]) for x in L.table()]))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 人} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    n = {"物": "物A", "人": "人物A"}
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            n.update({k: v for k, v in json.load(f).items() if k in n})
    import kotoyui_parser as KP
    res = run(n, KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, LE.VERSION, sha)).encode("utf-8"))
    for k, v in res["文"].items():
        o.write((json.dumps(dict(文=k, 種類=v["種類"], 解析=[(t[0], t[5], t[2], t[3], t[4]) for t in v["解析"]]), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(文=k, 移すの枠=v["移すの枠"], 外の述語=v["外の述語"], 入口=v["入口"]), ensure_ascii=False) + "\n").encode("utf-8"))
    o.write((json.dumps(dict(表=res["表"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
