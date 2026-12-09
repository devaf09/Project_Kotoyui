"""問いの入口 v0.7（聞き返しと訂正の取り下げ）の観測の道具。v0.6 を対照に並べる。

  python tools/i49zzzzz_front_ask_run.py --input <仕様.json> --out <出力.json> [--versions v0.6,v0.7,v0.8]（既定は v0.6,v0.7）
仕様.json = {"初期": [行], "問い": 文, "場面": {名: {"行": [行], "返事": {名: 行 か 行の一覧 か null}}}}
人が読んだ答え・期待は入れない（入っていたら止まる）。
場面ごと・版ごとに: 初期＋場面の行を受ける → 1 回目の問い → 聞き返し（ask_back。v0.6 は常に無し）→ 返事ごとに同じ状態から分かれ、
返事の行を受ける（null は返事なし）→ 2 回目の問い。質問が出なかった版でも、返事の行はそのまま受けさせて並べる（聞き返しの決まり無しで同じ行が来た時の対照）。
手で置いた値: 無し（観測の並べ方だけ）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
ALLOWED, SCENE = {"初期", "問い", "場面"}, {"行", "返事"}


def brief(a, talk):
    w = a["思考の波"]
    return dict(回答=a["回答"], 回答の出所=a["回答の出所"], 保留の理由=a["保留の理由"], 根拠=a["根拠"], 保留の内訳=a.get("保留の内訳"),
                候補=[dict(場所=c["場所"], 支持=c["支持"], 場所の行=c["場所の行"], 出典=[e for p in c["出典"] for e in p["行"]],
                         不明の出典=c["不明の出典"]) for c in w["候補"]] if w else None,
                支持の差=w["支持の差"] if w else None, 支持の比=w["支持の比"] if w else None, 説明の読み=w["説明の読み"] if w else None,
                聞き返しの記録=a.get("聞き返しの記録"), 最後に受けた行のした事=talk["波"]["記録"][-1]["刻み"] if talk["波"]["記録"] else None)


def observe(spec, F, parse, versions=None):
    versions = versions or (F.VERSION6, F.VERSION7)
    assert set(spec) <= ALLOWED, sorted(set(spec) - ALLOWED)
    q, out = spec["問い"], {}
    for name, sc in spec["場面"].items():
        assert set(sc) <= SCENE, sorted(set(sc) - SCENE)
        rec = dict(行=spec["初期"] + sc["行"], 版={})
        for ver in versions:
            t = F.open_talk(version=ver)
            for s in rec["行"]:
                t = F.hear(t, s, parse)
            first = F.ask(t, q, parse)
            t1, asked = F.ask_back(t, first)
            replies = {}
            for rname, line in sc.get("返事", {}).items():
                t2 = t1
                for one in ([] if line is None else line if isinstance(line, list) else [line]):
                    t2 = F.hear(t2, one, parse)
                second = F.ask(t2, q, parse)
                replies[rname] = dict(返事の行=line, 二回目=brief(second, t2), もう一度の質問=F.ask_back(t2, second)[1])
            rec["版"][ver] = dict(一回目=brief(first, t), 質問=asked, 返事ごと=replies)
        out[name] = rec
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--versions", default="v0.6,v0.7")
    a = ap.parse_args()
    import i49zzzzz_situation_front as F
    from i49zzzzz_shiori_run import make_parse
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    vers = [dict(zip(("v0.6", "v0.7", "v0.8"), (F.VERSION6, F.VERSION7, F.VERSION8)))[v] for v in a.versions.split(",")]
    res = dict(版=vers, 質問の文=F.ASK_BACK, 観測=observe(spec, F, make_parse(), vers))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)

    def show(b):
        return "%s %s %s" % (b["回答"], b["保留の理由"] or "", [(c["場所"], round(c["支持"], 5)) for c in b["候補"]] if b["候補"] else "")

    for name, rec in res["観測"].items():
        for ver, r in rec["版"].items():
            print(name, "|", ver[-4:], "| 一回目", show(r["一回目"]), "| 質問", "あり" if r["質問"] else "なし")
            for rn, x in r["返事ごと"].items():
                print("   ", name, "|", ver[-4:], "| 返事", rn, "→", show(x["二回目"]), "| もう一度の質問", "あり" if x["もう一度の質問"] else "なし")


if __name__ == "__main__":
    main()
