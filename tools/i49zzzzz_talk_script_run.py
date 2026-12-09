"""問いの入口の会話を、行と問いの並び（台本）で通す観測の道具。5「文で答える」と 6「出どころの経験」の試しに使う。

  python tools/i49zzzzz_talk_script_run.py --input <台本.json> --out <出力.json> [--version v0.7|v0.9] [--cache <解析済みの会話.json>]
台本.json = {"場面": {名: [{"行": 文} か {"問い": 文} か {"待つ": 刻み}, ...]}}。人が読んだ答え・期待は入れない（入っていたら止まる）。
場面ごとに状態を作り、順に通す。問いごとに: 入口の回答 → 出どころの経験の settle・note・lean → 文で答える。
--cache を渡した時だけ形の部品（Former）を作る。無ければ文は未接続。聞き返しはしない（v0.7 でも質問は出さない）。
v0.9 の時は、文で答える v0.2 と、入口の足しの 3 つの欄（提案への返事・辿り・指示の語）も並べる。
手で置いた値: 無し（観測の並べ方だけ）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
STEP = {"行", "問い", "待つ"}


def observe(spec, F, E, SAY, parse, version, former=None):
    assert set(spec) == {"場面"}, sorted(spec)
    out = {}
    for name, steps in spec["場面"].items():
        t, exp, rows = F.open_talk(version=version), E.new(), []
        for st in steps:
            assert len(st) == 1 and set(st) <= STEP, st
            if "行" in st:
                t = F.hear(t, st["行"], parse)
            elif "待つ" in st:
                t = F.wait(t, st["待つ"])
            else:
                a = F.ask(t, st["問い"], parse)
                exp = E.note(E.settle(exp, a), a) if (a["物の場所"] or {}).get("問いの物") else exp
                w = a["思考の波"]
                rows.append(dict(問い=st["問い"], 受けた行=len(t["行"]), 刻み=a["刻み"], 回答=a["回答"], 回答の出所=a["回答の出所"], 保留の理由=a["保留の理由"],
                                 根拠=a["根拠"], 保留の内訳=a.get("保留の内訳"), 支持の差=w["支持の差"] if w else None, 支持の比=w["支持の比"] if w else None,
                                 経験の読み=E.lean(exp, a), 経験=[dict(出どころ=e["出どころ"], 結果=e["結果"], 物=e["出典"]["物"]) for e in exp["経験"]],
                                 未確認=[p["物"] for p in exp["未確認"]], 文で答える=(SAY.say2 if version == F.VERSION9 else SAY.say)(a, st["問い"], former)))
                if version == F.VERSION9:                           # v0.9 の時だけ欄を足す（前の版の出力の形は変えない）
                    rows[-1].update(提案への返事=a["提案への返事"], 辿り=a["辿り"], 指示の語=a["指示の語"])
        out[name] = dict(行=[s["行"] for s in steps if "行" in s], 問いごと=rows, 経験の出典=exp["経験"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="v0.7", choices=("v0.6", "v0.7", "v0.9"))
    ap.add_argument("--cache")
    ap.add_argument("--probe", help="覗き口の印を書き出す先（別のファイル。本体の出力は変えない）")
    a = ap.parse_args()
    import i49zzzzz_probe as P
    import i49zzzzz_say as SAY
    import i49zzzzz_situation_front as F
    import i49zzzzz_source_exp as E
    from i49zzzzz_shiori_run import make_parse
    former, t0 = None, time.time()
    if a.cache:
        import i49zzy_form as Y          # 先に読む（intervention/past を道に足すのはこの部品）
        import i42_fused_flow as FF
        works = json.load(open(a.cache, encoding="utf-8"))
        works = works["works"] if isinstance(works, dict) and "works" in works else works
        former = Y.Former(FF.items(works))
        print("形の部品を作った", round(time.time() - t0, 1), "秒", flush=True)
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    ver = dict(zip(("v0.6", "v0.7", "v0.9"), (F.VERSION6, F.VERSION7, F.VERSION9)))[a.version]
    with P.watch() as marks:
        res = dict(版=[ver, E.VERSION, SAY.VERSION2 if ver == F.VERSION9 else SAY.VERSION], 形の材料="あり" if former else "なし", 観測=observe(spec, F, E, SAY, make_parse(), ver, former))
    if a.probe:
        with open(a.probe, "w", encoding="utf-8") as f:
            json.dump(dict(版=P.VERSION, 数=P.tally(marks), 印=marks), f, ensure_ascii=False, indent=1, default=str)
        print("覗き口", json.dumps(P.tally(marks), ensure_ascii=False))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for name, rec in res["観測"].items():
        for r in rec["問いごと"]:
            ln = r["経験の読み"]
            print(name, "|", r["受けた行"], "行 |", r["問い"], "→", r["回答"], r["保留の理由"] or "", "| 辿り", [(h["物"], h["場所"] or h["状態"]) for h in r.get("辿り") or []],
                  "| 指示", [(x["行"], x["状態"]) for x in (r.get("指示の語") or {}).get("指す側", [])], "| 経験からの候補", ln["経験からの候補"] if ln else "—", (ln or {}).get("理由") or "",
                  "| 経験", [(e["出どころ"], e["結果"]) for e in r["経験"]], "| 文", r["文で答える"]["文"] or r["文で答える"]["組まない理由"])


if __name__ == "__main__":
    main()
