"""報告の出典を、表には通さず横に残す読み出し（研究担当 #1095、測る側の claude、開発用）。部品は変えない。

  python tools/kotoyui_report_source_run.py --out 出力.json [--words 語.json]

文（物は {物}、人は {人}。実際の語は --words の 物・人。場所は「金庫」）。各文は独立に解析する。
  D1 直接     「2日目に{物}を金庫へ移しました。」
  D2 意向     「2日目に{物}を金庫へ移そうと思います。」
  Q1 引用     「{人}は『2日目に{物}を金庫へ移した』と報告しました。」
  R1 伝言甲   「司書は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。」
  R2 伝言乙   「助手は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。」
  O1 別の確認 「管理人は自分でも{物}が金庫にあるのを確認しました。」
  U1 出所不明 「{物}は金庫に移ったと聞きました。」
文ごとに別の欄で残す（表の有効な所在や票には通さない）:
  出来事     出来事の述語（見出し語が EVENT のどれか、文の中で最初のもの）と、その物・場所・日、完了（た が直接付くか）、否定。
  根までの道  出来事の述語から根までの掛かり（掛かり方と、掛かる先の見出し語）。
  伝達者     根の nsubj の句。無ければ「話し手」。
  原文の報告者の候補  根までの道の上の、根でない語に掛かる nmod（の 付き）と nsubj の句。無ければ「未確定」。
まとめ（数えるだけ、まとめない）:
  出来事の印（物・場所・日）ごとに文を並べる。
  再生の重複の候補: 同じ印で、原文の報告者の候補が同じ（空でない）で、伝達者が違う文の組。
  原文が未確定の文: 候補が空の文。
採点の期待（部品へは渡さない）: 研究担当の分け方。D1 話し手の直接、D2 意向で出来事でない、Q1 人物A の報告、R1・R2 は Q1 と同じ報告の再生（独立でない）、O1 は管理人の独立した観測（日は無い）、U1 は出所不明。
手で置いた値: 例の文、EVENT の見出し語 3 つ、期待の表。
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
import i49_time_slot as TS  # noqa: E402

VERSION = "報告の出典の読み出し v0.1"
EVENT = ("移す", "移る", "ある")
LINES = {
    "D1": ("直接", "2日目に{物}を金庫へ移しました。"),
    "D2": ("意向", "2日目に{物}を金庫へ移そうと思います。"),
    "Q1": ("引用", "{人}は『2日目に{物}を金庫へ移した』と報告しました。"),
    "R1": ("伝言甲", "司書は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。"),
    "R2": ("伝言乙", "助手は{人}の『2日目に{物}を金庫へ移した』という報告を伝えました。"),
    "O1": ("別の確認", "管理人は自分でも{物}が金庫にあるのを確認しました。"),
    "U1": ("出所不明", "{物}は金庫に移ったと聞きました。"),
}
EXPECT = dict(D1="話し手の直接", D2="出来事でない", Q1="人物Aの報告", R1="Q1の再生", R2="Q1の再生",
              O1="独立の観測", U1="出所不明")


def read_one(toks):
    by = {t[0]: t for t in toks}
    kids = TS._kids(toks)
    root = next((t for t in toks if t[3] == 0), None)
    ev = next((t for t in toks if t[1] in EVENT), None)
    out = dict(根=root[1] if root else None, 出来事=None, 根までの道=[], 伝達者="話し手", 原文の報告者の候補=[])
    if root:
        subj = [LE._phrase(c, by, kids) for c in kids.get(root[0], []) if c[4] == "nsubj"]
        if subj:
            out["伝達者"] = subj[0]
    if ev is None:
        out["原文の報告者の候補"] = "未確定"
        return out
    ch = kids.get(ev[0], [])
    thing = next((c for c in ch if c[4] == "obj"), None) or next((c for c in ch if c[4] == "nsubj"), None)
    place = next((c for c in ch if c[4] == "obl" and LE._case(c, kids) in ("に", "へ") and LE._day(c[0], by, kids) is None), None)
    day = next((d for d in (LE._day(c[0], by, kids) for c in ch if c[4] in ("obl", "nmod")) if d is not None), None)
    out["出来事"] = dict(述語=ev[1], 物=LE._phrase(thing, by, kids) if thing else None,
                       場所=LE._phrase(place, by, kids) if place else None, 日=day,
                       完了=any(c[4] == "aux" and c[1] == "た" for c in ch),
                       否定=[c[1] for c in ch if c[4] == "aux" and c[1] in LE.NEG])
    cand, cur = [], ev
    while cur is not None and cur[3] != 0:
        head = by.get(cur[3])
        out["根までの道"].append(dict(掛かり方=cur[4], 先=head[1] if head else None))
        if head is not None and head[3] != 0:
            for c in kids.get(head[0], []):
                if c[0] == cur[0]:
                    continue
                if c[4] == "nsubj" or (c[4] == "nmod" and LE._case(c, kids) == "の"):
                    cand.append(LE._phrase(c, by, kids))
        cur = head
    out["原文の報告者の候補"] = cand or "未確定"
    return out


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
            return {um(k): deep(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [deep(v) for v in x]
        return um(x)
    res = dict(版=VERSION, 部品=[LE.VERSION], 文={}, まとめ=None)
    reads = {}
    for k, (kind, s) in LINES.items():
        toks = parse(s.format(物=n["物"], 人=n["人"]))
        r = read_one(toks)
        reads[k] = r
        res["文"][k] = deep(dict(種類=kind, 期待=EXPECT[k], 解析=[list(t) for t in toks], 読み=r))
    groups = {}
    for k, r in reads.items():
        e = r["出来事"]
        key = "|".join(str(x) for x in (e["物"], e["場所"], e["日"])) if e else "出来事なし"
        groups.setdefault(key, []).append(k)
    pairs = []
    ks = list(reads)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            ra, rb = reads[a], reads[b]
            if not (ra["出来事"] and rb["出来事"]):
                continue
            same_key = all(ra["出来事"][f] == rb["出来事"][f] for f in ("物", "場所", "日"))
            ca, cb = ra["原文の報告者の候補"], rb["原文の報告者の候補"]
            if same_key and isinstance(ca, list) and ca == cb and ra["伝達者"] != rb["伝達者"]:
                pairs.append([a, b])
    res["まとめ"] = deep(dict(印ごと=groups, 再生の重複の候補=pairs,
                             原文が未確定=[k for k, r in reads.items() if r["原文の報告者の候補"] == "未確定"]))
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
        o.write((json.dumps(dict(文=k, 種類=v["種類"], 解析=[(t[0], t[5], t[1], t[2], t[3], t[4]) for t in v["解析"]]), ensure_ascii=False) + "\n").encode("utf-8"))
        o.write((json.dumps(dict(文=k, 期待=v["期待"], 読み=v["読み"]), ensure_ascii=False) + "\n").encode("utf-8"))
    o.write((json.dumps(dict(まとめ=res["まとめ"]), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
