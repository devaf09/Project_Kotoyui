"""問いの側に PRON を足す診断用の切り替えを、現行と比べる（326 節、掲示板 #781）。既定は変えない。
python tools/kotoyui_pron_switch_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import i49zzzzz_shiori_where as W  # noqa: E402

CASES = {
    "対照0 NOUN の品": (["甲「丙は表にある」"], "丙はどこ？"),
    "対照1 PRON の品": (["甲「己は表にある」"], "己はどこ？"),
    "対照2 指し先の無い代名詞": (["甲「それは裏にある」"], "丙はどこ？"),
    "対照3 直前に品": (["甲「丙を見た」", "甲「それは裏にある」"], "丙はどこ？"),
    "対照4 それを問う": (["甲「それは裏にある」"], "それはどこ？"),
    "対照5 品を言いそれを問う": (["甲「丙は表にある」"], "それはどこ？"),
    "対照6 人称代名詞": (["甲「彼は表にある」"], "彼はどこ？"),
}


def run(lines, q):
    b = B.Bot()
    for ln in lines:
        b.say(ln)
    r = b.ask(q)
    return dict(返事=r["返事"], 種類=r["種類"], 保留の理由=r["保留の理由"], 根拠=r["根拠"], 候補=r.get("候補"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {}
    for name, pos in (("現行", W.NOUNS), ("PRON を足す", W.NOUNS + ("PRON",))):
        W.ASK_POS = pos
        res[name] = {k: run(*v) for k, v in CASES.items()}
    W.ASK_POS = W.NOUNS
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for n, rr in res.items():
        for k, v in rr.items():
            print(n, k, v["返事"], v["種類"], v["保留の理由"], str(v["根拠"])[:80])


if __name__ == "__main__":
    main()
