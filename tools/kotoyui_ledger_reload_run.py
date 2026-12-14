"""所在の表の読み直し: 保存の前（A）、保存して同じ工程で読んだ表（B）、別の工程で読んだ表（C）を比べる（研究担当 #1107、429 節、測る側の claude、開発用）。

  python tools/kotoyui_ledger_reload_run.py --dir 出力のフォルダ

文の理解は通さない。物・出来事の日・出典・訂正の対象の ID は、406 節（kotoyui_place_ledger_run）と同じく診断側から手で渡す。
場合: 「移動→3日目戻し」「訂正→3日目戻し」。問い: 今、0日目、1日目、2日目、3日目、30日目（記録から遠い日）。対照に 全時点の否定 も読む。
C は、保存したファイルを新しい python の工程（--read）で読み、答えを JSON で返させる。
手で置いた値: 遠い日（30日目）、場合の 2 組、問いの 6 つ。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_place_ledger as PL  # noqa: E402
import kotoyui_place_ledger_run as P  # noqa: E402

VERSION = "所在の表の読み直し v0.1"
CASES = ("移動→3日目戻し", "訂正→3日目戻し")
ASK = P.ASK + [("30日目", 30)]


def answers(L):
    out = []
    for deny in (False, True):
        for name, d in ASK:
            r = L.at("物A", d, deny_all=deny)
            out.append(dict(読み="全時点の否定" if deny else "通常", 問い=name, 結果=r["結果"], 答え=r["答え"],
                            根拠=[list(x) for x in r["根拠"]], 問いの日=r["問いの日"]))
    return dict(件数=L.count(), 問い=out)


def build(case):
    L = PL.PlaceLedger()
    for s in P.CASES[case]:
        P.apply(L, s)
    return L


def run(folder, other=None):
    os.makedirs(folder, exist_ok=True)
    res = dict(版=VERSION, 部品=PL.VERSION, 場合={})
    for i, case in enumerate(CASES, 1):
        A = build(case)
        path = os.path.join(folder, "ledger_%d.json" % i)
        sha = A.save(path)
        B = PL.load(path)
        a, b = answers(A), answers(B)
        c = other(path) if other else None
        same = lambda x, y: x is not None and y is not None and x == y  # noqa: E731
        res["場合"][case] = dict(ファイル=os.path.basename(path), 大きさ=os.path.getsize(path), sha256=sha[:12],
                               A=a, B一致=same(a, b), C一致=same(a, c), C=c if c != a else "A と同じ",
                               一致した問い=dict(B=sum(x == y for x, y in zip(a["問い"], b["問い"])),
                                              C=sum(x == y for x, y in zip(a["問い"], (c or {}).get("問い", []))),
                                              全体=len(a["問い"])))
    return res


def in_new_process(path):
    p = subprocess.run([sys.executable, os.path.abspath(__file__), "--read", path], capture_output=True)
    if p.returncode != 0:
        return dict(誤り=p.stderr.decode("utf-8", "replace")[-500:])
    return json.loads(p.stdout.decode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--read", default=None, help="（内部）保存した表を読み、答えを JSON で出す")
    a = ap.parse_args()
    if a.read:
        sys.stdout.buffer.write(json.dumps(answers(PL.load(a.read)), ensure_ascii=False).encode("utf-8"))
        return
    res = run(a.dir, in_new_process)
    out = os.path.join(a.dir, "out.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()[:12]
    o = sys.stdout.buffer
    o.write(("%s / %s / 出力 sha256 %s\n" % (VERSION, PL.VERSION, sha)).encode("utf-8"))
    for c, v in res["場合"].items():
        o.write((json.dumps(dict(場合=c, ファイル=v["ファイル"], 大きさ=v["大きさ"], sha256=v["sha256"], 件数=v["A"]["件数"],
                                 B一致=v["B一致"], C一致=v["C一致"], 一致した問い=v["一致した問い"]), ensure_ascii=False) + "\n").encode("utf-8"))
        for q in v["A"]["問い"]:
            o.write((json.dumps(dict(場合=c, **q), ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
