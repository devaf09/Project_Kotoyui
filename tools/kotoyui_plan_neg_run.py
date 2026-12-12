"""予定・否定の最小の動詞の対: 語りの行が場所の報告に入るかと、解析に何が残っているかの観測（333 節）。既定は変えない。
337 節: 語りの疑問 2 行（「丙は裏にある？」「丙を裏に入れたか？」）と、保存の行の 疑問 の欄を足した。
335 節: 「望んだ」「忘れた」の 2 行と、外側の名詞が文の根の時だけ落とす「別集計 2」を足した。
334 節: 完了の対照 2 行と、係り方（述語が名詞に係る節 acl）で場所の報告を落とす「別集計」を足した（道具の中だけ。本体は変えない）。
python tools/kotoyui_plan_neg_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402
import i49zzzzz_shiori_observe as O  # noqa: E402

CASES = {"完了": "丙を裏に入れた。", "否定": "丙を裏に入れなかった。", "予定": "丙を裏に入れる予定だ。", "つもり": "丙を裏に入れるつもりだ。",
         "完了・独立の所在": "裏に入れた丙は、今も裏にある。", "完了・従属": "丙を裏に入れたことを確認した。",
         "望んだ": "丙を裏に入れることを望んだ。", "忘れた": "丙を裏に入れたことを忘れた。",
         "疑問・ある": "丙は裏にある？", "疑問・入れた": "丙を裏に入れたか？"}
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
        words = {w["位置"]: w for w in O.word_table(parse(line))}
        rows = []
        for r in t["波"]["保存"]["行"]:
            w = words.get(r.get("述語の位置")) or {}
            head = words.get(w.get("係り先の位置")) or {}
            rows.append(dict(否定=r.get("否定"), 疑問=r.get("疑問"), 場所=[p["表示"] for p in r.get("場所") or []],
                             物=[n["句"] for n in r.get("ほかの名詞") or []], 述語=r.get("述語") or r.get("原形"),
                             述語の係り方=w.get("依存ラベル"), 外側=dict(原形=head.get("原形"), UPOS=head.get("UPOS"), 依存=head.get("依存ラベル")),
                             報告に成る=bool(not r.get("否定") and r.get("場所") and r.get("ほかの名詞")),
                             別集計で残る=bool(not r.get("否定") and r.get("場所") and r.get("ほかの名詞")) and w.get("依存ラベル") != "acl",
                             別集計2で残る=bool(not r.get("否定") and r.get("場所") and r.get("ほかの名詞"))
                             and not (w.get("依存ラベル") == "acl" and head.get("依存ラベル") == "ROOT")))
        kept = [(r["物"][0], r["場所"][0]) for r in rows if r["別集計で残る"]]
        mine = [pl for it, pl in kept if it == "丙"]
        mine2 = [r["場所"][0] for r in rows if r["別集計2で残る"] and r["物"][0] == "丙"]
        ans = {}
        for core in ("循環", "刻み整数"):
            b = B.Bot(core=core)
            b.say(BASE)
            b.say(line)
            r = b.ask("丙はどこ？")
            ans[core] = dict(返事=r["返事"], 種類=r["種類"], 保留の理由=r["保留の理由"])
        res[name] = dict(行=line, 報告=T._pairs(line, parse), 保存の行=rows, 別集計の答え=mine[-1] if mine else "表", 別集計2の答え=mine2[-1] if mine2 else "表",
                         語=[dict(位置=w["位置"], 原形=w["原形"], UPOS=w["UPOS"], 依存=w["依存ラベル"], 係り先=w["係り先の位置"])
                            for w in O.word_table(parse(line))], 答え=ans)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for name, v in res.items():
        print(name, "報告", v["報告"], "保存の行", v["保存の行"], "答え", {k: (x["返事"], x["種類"]) for k, x in v["答え"].items()},
              "別集計の答え", v["別集計の答え"], "別集計2の答え", v["別集計2の答え"])
        print("  語", [(w["原形"], w["UPOS"], w["依存"], w["係り先"]) for w in v["語"]])


if __name__ == "__main__":
    main()
