"""時点の表現を物の候補から除いて別欄に残せるかの観測（340 節、掲示板 #840）。道具の中だけの切り替えで、本体・既定は変えない。
読み方: 解析器（GiNZA の形態素の細かい品詞 tag_）が「副詞可能」と付けた名詞を、時点の表現として物の欄から除き、時点の欄に移す。
固有表現の札（ent_type_）は記録だけ。意味を時点に変換しない。回答・票は 339 節と同じ事を確かめるだけ。
python tools/kotoyui_time_mark_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_time_order_run as R  # noqa: E402

MARK = "副詞可能"   # 手で置いた値: 時点の表現と読む解析器の品詞の札（1 つ）
ANS_339 = {"順・今": ("裏", "分かりません"), "順・さっき": ("裏", "分かりません"),
           "逆順・今": ("表の中", "表の中"), "逆順・さっき": ("表の中", "表の中")}   # 339 節の (循環, 刻み整数) の返事


def tokens(nlp, text):
    return [dict(位置=i, 表層=t.text, 原形=t.lemma_, UPOS=t.pos_, 細品詞=t.tag_, 依存=t.dep_, 固有表現=t.ent_type_ or None)
            for i, t in enumerate(nlp(text), 1)]


def read_line(nlp, parse, line):
    toks = tokens(nlp, line)
    mark = {w["原形"] for w in toks if MARK in w["細品詞"]}
    t = T.L.F.open_talk(version=T.L.F.VERSION9)
    t = T.L.F.hear(t, line, parse)
    rows = []
    for r in t["波"]["保存"]["行"]:
        things = [n["句"] for n in r.get("ほかの名詞") or []]
        rows.append(dict(物の欄=things, 場所=[p["表示"] for p in r.get("場所") or []], 述語=r.get("述語") or r.get("原形"),
                         否定=r.get("否定"), 疑問=r.get("疑問"),
                         物=[x for x in things if x not in mark], 時点=[x for x in things if x in mark]))
    return dict(行=line, 語=toks, 時点の札が付いた語=sorted(mark), 保存の行=rows, 元の報告=T._pairs(line, parse))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import spacy
    nlp = spacy.load("ja_ginza")
    parse = B._real_parse()
    res = dict(設定=dict(版=B.VERSION, 手で置いた値=dict(MARK=MARK), 行=R.ORDERS, 問い=R.QUESTIONS), 条件={}, 問い={})
    for q, qs in R.QUESTIONS.items():
        toks = tokens(nlp, qs)
        res["問い"][q] = dict(問い=qs, 語=toks, 時点=[w["原形"] for w in toks if MARK in w["細品詞"]])
    for on, lines in R.ORDERS.items():
        read = [read_line(nlp, parse, ln) for ln in lines]
        for q, qs in R.QUESTIONS.items():
            got = []
            for core in ("循環", "刻み整数"):
                b = B.Bot(core=core)
                for ln in lines:
                    b.say(ln)
                got.append(b.ask(qs)["返事"])
            key = f"{on}・{q}"
            res["条件"][key] = dict(行の読み=read, 問いの時点=res["問い"][q]["時点"], 返事=dict(循環=got[0], 刻み整数=got[1]),
                                   返事は339と同じ=tuple(got) == ANS_339[key])
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for q, v in res["問い"].items():
        print("問い", v["問い"], "時点", v["時点"], [(w["表層"], w["細品詞"], w["固有表現"]) for w in v["語"]])
    for k, v in res["条件"].items():
        print(k, "問いの時点", v["問いの時点"], "返事", v["返事"], "339と同じ", v["返事は339と同じ"])
        for r in v["行の読み"]:
            print("  ", r["行"], [(x["物"], x["場所"], x["時点"]) for x in r["保存の行"]], "札", r["時点の札が付いた語"],
                  [(w["表層"], w["細品詞"], w["固有表現"]) for w in r["語"]])


if __name__ == "__main__":
    main()
