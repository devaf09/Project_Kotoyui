"""今と「さっき」の所在の読み分け（339 節、掲示板 #836 の依頼）。現行版の通常入口（循環）に、所在の 2 行を順と逆順で渡し、
「今どこ？」と「さっきどこ？」を各々独立に問う（計 4 条件、各 1 回）。既定は変えない。比べの為に 刻み整数 の答えも並べる。
python tools/kotoyui_time_order_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402
import i49zzzzz_shiori_observe as O  # noqa: E402

NOW_LINE = "丙は表の中にある。"
BEFORE_LINE = "さっきまで丙は裏にあった。"
ORDERS = {"順": [NOW_LINE, BEFORE_LINE], "逆順": [BEFORE_LINE, NOW_LINE]}
QUESTIONS = {"今": "丙は今どこ？", "さっき": "丙はさっきどこにあった？"}
EXPECT = {"今": "表", "さっき": "裏"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    parse = B._real_parse()
    res = dict(設定=dict(版=B.VERSION, 行=ORDERS, 問い=QUESTIONS, 期待=EXPECT), 行の読み={}, 条件={})
    for line in (NOW_LINE, BEFORE_LINE):
        t = T.L.F.open_talk(version=T.L.F.VERSION9)
        t = T.L.F.hear(t, line, parse)
        res["行の読み"][line] = dict(報告=T._pairs(line, parse),
                                 保存の行=[dict(否定=r.get("否定"), 疑問=r.get("疑問"), 場所=[p["表示"] for p in r.get("場所") or []],
                                             物=[n["句"] for n in r.get("ほかの名詞") or []], 述語=r.get("述語") or r.get("原形"))
                                        for r in t["波"]["保存"]["行"]],
                                 語=[(w["原形"], w["UPOS"], w["依存ラベル"], w["係り先の位置"]) for w in O.word_table(parse(line))])
    for q, qs in QUESTIONS.items():
        res["行の読み"][qs] = dict(語=[(w["原形"], w["UPOS"], w["依存ラベル"], w["係り先の位置"]) for w in O.word_table(parse(qs))])
    for on, lines in ORDERS.items():
        for q, qs in QUESTIONS.items():
            ans = {}
            for core in ("循環", "刻み整数"):
                b = B.Bot(core=core)
                for ln in lines:
                    b.say(ln)
                r = b.ask(qs)
                ans[core] = dict(返事=r.get("返事"), 種類=r.get("種類"), 保留の理由=r.get("保留の理由"), 根拠=r.get("根拠"),
                                 候補=r.get("候補"), 聞き返し=r.get("聞き返し"), 全部=r)
            res["条件"][f"{on}・{q}"] = dict(期待=EXPECT[q], 答え=ans)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for k, v in res["行の読み"].items():
        print(k, {x: y for x, y in v.items() if x != "語"})
    for k, v in res["条件"].items():
        print(k, "期待", v["期待"], {c: (x["返事"], x["種類"], x["保留の理由"]) for c, x in v["答え"].items()})


if __name__ == "__main__":
    main()
