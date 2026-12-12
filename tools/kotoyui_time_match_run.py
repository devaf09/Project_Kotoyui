"""文から拾った時点の表現と、問いの時点を対応付ける診断（343 節、掲示板 #849）。観測だけ、本体・既定・回答は変えない。
各行の所在の組（物, 場所）に、その文から 342 節の決まり（副詞可能・nmod の子なし）で拾った時点の語を付ける。
問いから同じ決まりで時点の語を拾い、同じ語の付いた丙の組を探す。1 つなら答え、0 なら答え無し、2 つ以上なら保留。後着で埋めない。
時刻の数値は使わない。比べに、今の通常入口（循環）の答えも並べる。
python tools/kotoyui_time_match_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402
import kotoyui_time_mark_run as M  # noqa: E402

ITEM = "丙"
SETS = {"明示": ["丙は今、表の中にある。", "丙はさっきまで裏にあった。"],
        "無印": ["丙は表の中にある。", "さっきまで丙は裏にあった。"]}   # 無印 = 339 節（#836）の行
QUESTIONS = {"今": "丙は今どこ？", "さっき": "丙はさっきどこにあった？"}
EXPECT = {("明示", "今"): "表の中", ("明示", "さっき"): "裏", ("無印", "今"): None, ("無印", "さっき"): "裏"}


def times(nlp, text):
    return [t.text for t in nlp(text) if M.MARK in t.tag_ and not any(c.dep_ == "nmod" for c in t.children)]


def rows_of(nlp, parse, line, n):
    tl = T.L.F.hear(T.L.F.open_talk(version=T.L.F.VERSION9), line, parse)
    tw = times(nlp, line)
    out = []
    for r in tl["波"]["保存"]["行"]:
        if r.get("否定") or r.get("疑問"):
            continue
        things = [x["句"] for x in r.get("ほかの名詞") or []]
        for pl in [p["表示"] for p in r.get("場所") or []]:
            out.append(dict(行=n, 物の欄=things, 場所=pl, 時点=tw, 場所が時点の語=pl in tw))
    return out


def match(rows, qt):
    if len(qt) != 1:
        return dict(答え=None, 種類="問いの時点が 1 つでない", 根拠の行=[], 候補=[])
    hit = [r for r in rows if ITEM in r["物の欄"] and qt[0] in r["時点"] and not r["場所が時点の語"]]
    places = sorted({r["場所"] for r in hit})
    if not places:
        return dict(答え=None, 種類="答え無し", 根拠の行=[], 候補=[])
    if len(places) > 1:
        return dict(答え=None, 種類="保留", 根拠の行=sorted({r["行"] for r in hit}), 候補=places)
    return dict(答え=places[0], 種類="答え", 根拠の行=sorted({r["行"] for r in hit}), 候補=places)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import spacy
    nlp = spacy.load("ja_ginza")
    parse = B._real_parse()
    res = dict(設定=dict(版=B.VERSION, 手で置いた値=dict(MARK=M.MARK), 行=SETS, 問い=QUESTIONS,
                       期待={f"{k[0]}・{k[1]}": v for k, v in EXPECT.items()}), 問いの時点={}, 条件={})
    for q, qs in QUESTIONS.items():
        res["問いの時点"][q] = times(nlp, qs)
    for s, lines in SETS.items():
        for on, order in (("順", lines), ("逆順", lines[::-1])):
            rows = [r for n, ln in enumerate(order, 1) for r in rows_of(nlp, parse, ln, n)]
            for q, qs in QUESTIONS.items():
                b = B.Bot(core="循環")
                for ln in order:
                    b.say(ln)
                m = match(rows, res["問いの時点"][q])
                exp = EXPECT[(s, q)]
                res["条件"][f"{s}・{on}・{q}"] = dict(行=order, 組=rows, 照合=m, 期待=exp, 合う=m["答え"] == exp,
                                                  循環の答え=b.ask(qs)["返事"])
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print("問いの時点", res["問いの時点"])
    for k, v in res["条件"].items():
        print(k, "期待", v["期待"], "照合", (v["照合"]["答え"], v["照合"]["種類"], v["照合"]["根拠の行"], v["照合"]["候補"]),
              "合う", v["合う"], "循環", v["循環の答え"])
        print("   組", [(r["行"], r["物の欄"], r["場所"], r["時点"], r["場所が時点の語"]) for r in v["組"]])
    n = {s: sum(v["合う"] for k, v in res["条件"].items() if k.startswith(s)) for s in SETS}
    print("合う数", n)


if __name__ == "__main__":
    main()
