"""予定・否定の最小の動詞の対: 語りの行が場所の報告に入るかと、解析に何が残っているかの観測（333 節）。既定は変えない。
python tools/kotoyui_plan_neg_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402
import i49zzzzz_shiori_observe as O  # noqa: E402

CASES = {"完了": "丙を裏に入れた。", "否定": "丙を裏に入れなかった。", "予定": "丙を裏に入れる予定だ。", "つもり": "丙を裏に入れるつもりだ。"}
BASE = "丙は表にある。"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    parse = B._real_parse()
    res = {}
    for name, line in CASES.items():
        t = T.L.F.open_talk(version=T.L.F.VERSION9)
        t = T.L.F.hear(t, line, parse)
        rows = [dict(否定=r.get("否定"), 場所=[p["表示"] for p in r.get("場所") or []],
                     物=[n["句"] for n in r.get("ほかの名詞") or []], 述語=r.get("述語") or r.get("原形"))
                for r in t["波"]["保存"]["行"]]
        ans = {}
        for core in ("循環", "刻み整数"):
            b = B.Bot(core=core)
            b.say(BASE)
            b.say(line)
            r = b.ask("丙はどこ？")
            ans[core] = dict(返事=r["返事"], 種類=r["種類"], 保留の理由=r["保留の理由"])
        res[name] = dict(行=line, 報告=T._pairs(line, parse), 保存の行=rows,
                         語=[dict(位置=w["位置"], 原形=w["原形"], UPOS=w["UPOS"], 依存=w["依存ラベル"], 係り先=w["係り先の位置"])
                            for w in O.word_table(parse(line))], 答え=ans)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for name, v in res.items():
        print(name, "報告", v["報告"], "保存の行", v["保存の行"], "答え", {k: (x["返事"], x["種類"]) for k, x in v["答え"].items()})
        print("  語", [(w["原形"], w["UPOS"], w["依存"], w["係り先"]) for w in v["語"]])


if __name__ == "__main__":
    main()
