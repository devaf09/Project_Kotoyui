"""文の全部の語を見て、時点の表現を拾う観測（342 節、掲示板 #846）。観測だけ、本体・既定・回答は変えない。
読み方: 解析器の細かい品詞に「副詞可能」が付き、の で係る語（依存 nmodの子）を持たない名詞を時点と読む。
拾った語に nmod で係る語は無いので、句は語そのもの。参考に、その語が nmod で係る先の句（係り先と、係り先の nmodの子を並べた物）も記録する。
python tools/kotoyui_time_mark3_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402
import kotoyui_time_mark_run as M  # noqa: E402

# 名前 → (行, 正しい時点の句の一覧)。既存 = 340・341 節の行（再取得）、新しい = #846 の反証候補（物と場所は記号）
OLD = {"表の中": ("丙は表の中にある。", []), "さっきまで": ("さっきまで丙は裏にあった。", ["さっき"]),
       "昨日": ("昨日、丙は裏にあった。", ["昨日"]), "今朝": ("今朝、丙は裏にあった。", ["今朝"]),
       "から": ("さっきから丙は裏にある。", ["さっき"]), "前・場所": ("丙は入口の前にある。", []),
       "前・時間": ("前に、丙は裏にあった。", ["前"]), "中・対象": ("丁の中を調べた。", [])}
NEW = {"昨日の朝": ("昨日の朝、丙は裏にあった。", ["昨日の朝"]), "前・方向": ("丙は前を向いた。", []),
       "中・場所": ("丙は中にある。", [])}


def nmod_phrase(t):
    kids = [c for c in t.children if c.dep_ == "nmod"]
    if not kids:
        return t.text
    lo = min(min(x.i for x in c.subtree) for c in kids)
    return t.doc[lo:t.i + 1].text


def read(nlp, parse, line, gold):
    doc = nlp(line)
    words = [dict(表層=t.text, 細品詞=t.tag_, 依存=t.dep_, 係り先=t.head.text if t.head.i != t.i else None,
                  nmodの子=[c.text for c in t.children if c.dep_ == "nmod"],
                  助詞=[c.text for c in t.children if c.dep_ == "case"]) for t in doc]
    picked = []
    for t in doc:
        if M.MARK in t.tag_ and not any(c.dep_ == "nmod" for c in t.children):
            picked.append(dict(語=t.text, 依存=t.dep_, 助詞=[c.text for c in t.children if c.dep_ == "case"],
                               係り先=t.head.text, 係り先の句=nmod_phrase(t.head) if t.dep_ == "nmod" else None))
    tl = T.L.F.hear(T.L.F.open_talk(version=T.L.F.VERSION9), line, parse)
    places = sorted({p["表示"] for r in tl["波"]["保存"]["行"] for p in r.get("場所") or []})
    got = [p["語"] for p in picked]
    full = [g for g in gold if g in got]
    part = [g for g in gold if g not in got and any(w in g for w in got)]
    lost = [g for g in gold if g not in got and not any(w in g for w in got)]
    gold_words = "".join(gold)
    wrong = [w for w in got if w not in gold_words]   # 場所・方向・対象 → 時間
    t2p = [p for p in places if any(p in g or g in p for g in gold)]   # 時間 → 場所
    return dict(行=line, 正しい時点=gold, 語=words, 拾った=picked, 場所の欄=places,
                判定=dict(全部取れた=full, 部分取得=part, 取りこぼし=lost, 場所等から時間へ=wrong, 時間から場所へ=t2p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import spacy
    nlp = spacy.load("ja_ginza")
    parse = B._real_parse()
    res = dict(設定=dict(版=B.VERSION, 手で置いた値=dict(MARK=M.MARK), 決まり="副詞可能 かつ nmodの子なし"), 既存={}, 新しい={}, 数={})
    for group, cases in (("既存", OLD), ("新しい", NEW)):
        for name, (line, gold) in cases.items():
            res[group][name] = read(nlp, parse, line, gold)
        js = [v["判定"] for v in res[group].values()]
        res["数"][group] = {k: sum(len(j[k]) for j in js) for k in js[0]}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for group in ("既存", "新しい"):
        for name, v in res[group].items():
            print(group, name, v["行"], "正しい", v["正しい時点"], "拾った", [(p["語"], p["依存"], p["助詞"], p["係り先"], p["係り先の句"]) for p in v["拾った"]],
                  "場所の欄", v["場所の欄"], "判定", {k: x for k, x in v["判定"].items() if x})
            print("    語", [(w["表層"], w["細品詞"], w["依存"], w["係り先"], w["nmodの子"]) for w in v["語"]])
        print("数", group, res["数"][group])


if __name__ == "__main__":
    main()
