"""最小の認知循環の完成試験 v1（掲示板 #625）の観測の道具。部品は変えない。測るだけ。

  python tools/i49zzzzz_cycle_run.py --input <仕様.json> --out <出力.json> [--version v0.3|v0.4|v0.5|v0.7|v0.9]（入口の欄の版。既定は v0.3）
仕様.json = {"初期": [行], "初期の問い": [問い], "分岐": {名: [行]}, "問い": [問い], "後の入力": [行],
            "未見": {名: [行]}, "未見の問い": [問い], "未見の元": [分岐の名]}
行は本文の文字列（話者と「」を含む、原文のまま）。人が読んだ答え・期待は入れない。
観測点: 初期 / 各分岐の 直前（= 初期）・直後・後の入力の後 / 未見の元の各分岐の直後から未見の各世界。
各観測点で、問いごとに 2 通りを別々の欄に出す。互いに混ぜない。
  入口 = 問いの入口（F.answer）に、その点までの本文の全行と問いを一緒に与える（照会の時に全行を読み直す。保存した状態は使わない）。
  診断 = 物の場所の読み出しの keep で受けた順に保存した状態だけを、read で読む（本文は与えない）。
状態は分岐ごとに複製から足す（keep は元の状態を変えない）。問いは状態を変えない（read は読むだけ）。
行の ID は、その世界で受けた順の番号（1 始まり）の文字列。乱数なし。時刻は無い（受けた順だけ）。
手で置いた値: 無し（観測点の並べ方だけ）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)


def _world(lines, state, new, keep):
    """→ (足した後の行の一覧, 足した後の状態)。元の一覧と状態は変えない。"""
    start = len(lines)
    added = [dict(ID=str(start + i + 1), 文=s) for i, s in enumerate(new)]
    return lines + list(new), keep(added, state)


def _point(lines, state, before, questions, answer, read):
    old = len(before["行"]) if before else 0
    return dict(受けた行=list(lines), 状態=state["行"], 足された状態の行=state["行"][old:],
                問い={q: dict(入口=answer(lines, q), 診断=read(state, q)) for q in questions})


def observe(spec, keep, read, answer):
    """keep(行の一覧, 状態) → 状態、read(状態, 問い) → 出力、answer(行の文字列の一覧, 問い) → 出力。"""
    qs = spec["問い"]
    l0, s0 = _world([], None, spec["初期"], keep)
    out = {"初期": _point(l0, s0, None, spec.get("初期の問い", qs), answer, read)}
    kept = {}
    for name, new in spec["分岐"].items():
        out[name + "・直前"] = _point(l0, s0, s0, qs, answer, read)
        l1, s1 = _world(l0, s0, new, keep)
        out[name + "・直後"] = _point(l1, s1, s0, qs, answer, read)
        kept[name] = (l1, s1)
        l2, s2 = _world(l1, s1, spec.get("後の入力", []), keep)
        out[name + "・後の入力の後"] = _point(l2, s2, s1, qs, answer, read)
    for name in spec.get("未見の元", []):
        l1, s1 = kept[name]
        for u, new in spec.get("未見", {}).items():
            l3, s3 = _world(l1, s1, new, keep)
            out[name + "・" + u] = _point(l3, s3, s1, spec["未見の問い"], answer, read)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="v0.3", choices=("v0.3", "v0.4", "v0.5", "v0.7", "v0.9"))
    a = ap.parse_args()
    import i49zzzzz_shiori_where as W
    import i49zzzzz_situation_front as F
    from i49zzzzz_shiori_run import make_parse
    parse = make_parse()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    ver = {"v0.4": F.VERSION4, "v0.5": F.VERSION5, "v0.7": F.VERSION7, "v0.9": F.VERSION9}.get(a.version, F.VERSION)
    fn = F.ANSWERS[ver]
    res = observe(spec, lambda rows, st: W.keep(rows, parse, state=st), lambda st, q: W.read(st, q, parse),
                  lambda lines, q: fn(dict(id="x", lines=lines, question=q), parse))
    s = json.dumps(dict(入口の版=ver, 診断の版=W.VERSION, 観測点=res), ensure_ascii=False, indent=1)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(s)


if __name__ == "__main__":
    main()
