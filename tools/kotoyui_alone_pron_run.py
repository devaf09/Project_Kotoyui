"""単独の代名詞を指す側に数える切り替え（ALONE）の観測（327 節、掲示板 #784〜#786）。既定は変えない。
python tools/kotoyui_alone_pron_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import i49zzzzz_shiori_observe as O  # noqa: E402
import i49zzzzz_shiori_refer as RF  # noqa: E402

Q = "それはどこ？"
CASES = {
    "(i) 前に品 1 つ": ["甲「丙を見た」", "甲「それは裏にある」", Q],
    "(ii) 前に品 2 つ": ["甲「丙と丁を見た」", "甲「それは裏にある」", Q],
    "(iii) 前に何も無い": ["甲「それは裏にある」", Q],
    "(iv) 前に品と場所": ["甲「丙を表で見た」", "甲「それは裏にある」", Q],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    parse = B._real_parse()
    res = {}
    for name, texts in CASES.items():
        lines = [dict(ID=str(i + 1), 文=t) for i, t in enumerate(texts)]
        res[name] = dict(
            解析=[[dict(位置=r["位置"], 原形=r["原形"], UPOS=r["UPOS"], 依存=r["依存ラベル"]) for r in O.word_table(parse(t))]
                for t in texts],
            切={m: RF.resolve(lines, parse, m) for m in ("絞らない",)})
        RF.ALONE = True
        try:
            res[name]["入"] = {m: RF.resolve(lines, parse, m) for m in ("絞らない", "直前")}
        finally:
            RF.ALONE = False
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for name, v in res.items():
        print(name, "切の指す側", len(v["切"]["絞らない"]))
        for m, rows in v["入"].items():
            for r in rows:
                print(" ", m, "行", r["行"], r.get("種類", "限定"), "候補", len(r["候補"]), r.get("候補の句"), r["状態"], r["理由"], r["指し先"])


if __name__ == "__main__":
    main()
