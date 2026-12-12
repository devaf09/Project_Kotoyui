"""時刻の核 v0.1 の固定点（324 節、掲示板 #775）を 1 回流す。python tools/kotoyui_time_core_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core  # noqa: E402,F401

CASES = {
    "例1a 日またぎ": [["丙を上に入れた。"], ["?丙はどこ？"]],
    "例1b 日またぎで動く": [["丙を上に入れた。"], ["丙を下に入れた。", "?丙はどこ？"]],
    "例2 語りとセリフ": [["丙は表にあった。", "甲「丙は裏にある」", "?丙はどこ？"]],
    "例4 予定": [["丙を上に入れた。", "丙を左に入れる予定だ。", "?丙はどこ？"]],
}


def run(core, days):
    b, out = B.Bot(core=core), []
    for i, d in enumerate(days):
        if i:
            b.next_day()
        for line in d:
            if line.startswith("?"):
                r = b.ask(line[1:])
                out.append(dict(問い=line[1:], 返事=r["返事"], 種類=r["種類"], 保留の理由=r["保留の理由"],
                                候補=r.get("候補"), 状況=r.get("状況")))
            else:
                b.say(line)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {c: {k: run(c, v) for k, v in CASES.items()} for c in ("循環", "刻み", "刻み整数")}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(dict(版=kotoyui_time_core.VERSION, 結果=res), f, ensure_ascii=False, indent=1, default=str)
    for c, rr in res.items():
        for k, v in rr.items():
            x = v[-1]
            print(c, k, x["返事"], x["種類"], x["保留の理由"], [(y["場所"], y.get("印")) for y in x["候補"] or []],
                  (x["状況"] or {}).get("根拠の行"))


if __name__ == "__main__":
    main()
