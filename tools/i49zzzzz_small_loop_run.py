"""小さな認知循環 v0.1 の観測の道具。条件ごとに、日の並び（1 日 = 行・問い・待つ の台本）を通す。

  python tools/i49zzzzz_small_loop_run.py --input <仕様.json> --out <出力.json> [--cache <解析済みの会話.json>]
仕様.json = {"条件": {名: [[1 日目の台本], [2 日目の台本], ...]}}。台本の 1 段 = {"行": 文} か {"問い": 文} か {"待つ": 刻み}。
人が読んだ答え・期待は入れない（入っていたら止まる）。条件どうしは何も持ち越さない（条件ごとに経験は空から始める）。
--cache を渡した時だけ形の部品を作り、文で答える v0.2 の文を並べる。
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


def observe(spec, L, parse, say=None, mark=False, refer=False, note=False, link=False):
    assert set(spec) == {"条件"}, sorted(spec)
    kw = dict(**(dict(mark=True) if mark else {}), **(dict(refer=True) if refer else {}), **(dict(note=True) if note else {}), **(dict(link=True) if link else {}))
    return {name: L.run(days, parse, say, **kw) for name, days in spec["条件"].items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache")
    ap.add_argument("--probe", help="覗き口の印を書き出す先（別のファイル。本体の出力は変えない）")
    ap.add_argument("--mark", action="store_true", help="修飾を残す（物の名に掛かる述語の印つきの鍵で物を持つ。開発用の比較。既定は無し）")
    ap.add_argument("--refer", action="store_true", help="観測の時だけ: 入口の「指示の語」の欄を記録と覗き口に写す（回答・票は変えない。既定は無し）")
    ap.add_argument("--note", action="store_true", help="開発用: 出来事の控え（質問の前に、言及と出来事の関係を控えて経路を記す。回答・票は変えない。既定は無し）")
    ap.add_argument("--link", action="store_true", help="開発用: 終わりまで辿れた経路だけを、その問いの場所の読み出しに使う（--mark と --note が要る。状態・票は変えない。既定は無し）")
    a = ap.parse_args()
    import i49zzzzz_say as SAY
    import i49zzzzz_probe as P
    import i49zzzzz_trace as TR
    import i49zzzzz_small_loop as L
    from i49zzzzz_shiori_run import make_parse
    say, t0 = None, time.time()
    if a.cache:
        import i49zzy_form as Y          # 先に読む（intervention/past を道に足すのはこの部品）
        import i42_fused_flow as FF
        works = json.load(open(a.cache, encoding="utf-8"))
        works = works["works"] if isinstance(works, dict) and "works" in works else works
        former = Y.Former(FF.items(works))
        print("形の部品を作った", round(time.time() - t0, 1), "秒", flush=True)
        say = lambda ans, q: SAY.say2(ans, q, former)   # noqa: E731
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    with P.watch() as marks:
        res = dict(形の材料="あり" if say else "なし", **(dict(修飾を残す=True) if a.mark else {}), **(dict(指示の語を写す=True) if a.refer else {}), **(dict(出来事の控え=True) if a.note else {}), **(dict(経路を読み出しに使う=True) if a.link else {}), 観測=observe(spec, L, make_parse(), say, a.mark, a.refer, a.note, a.link))
    if a.probe:
        with open(a.probe, "w", encoding="utf-8") as f:
            json.dump(dict(版=P.VERSION, 追跡の版=TR.VERSION, 数=P.tally(marks), 印=marks), f, ensure_ascii=False, indent=1, default=str)
        print("覗き口", json.dumps(P.tally(marks), ensure_ascii=False))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for name, rec in res["観測"].items():
        for rows in rec["日ごと"]:
            for r in rows:
                j = r["判断"]
                print(name, "|", r["日"], "日目 |", r["受けた行"], "行 |", r["問い"], "→ 入口", r["入口の回答"], r["保留の理由"] or "", "| 聞き返し", "あり" if r["聞き返し"] else "なし",
                      "| 判断", j["種類"], j["中身"] or "", "| 経験", [(e["出どころ"], e["結果"], e["日"]) for e in r["経験"]], "| 文", (r["文"] or {}).get("文"))


if __name__ == "__main__":
    main()
