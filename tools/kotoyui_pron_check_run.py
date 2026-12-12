"""代名詞（PRON）に成る 1 字の品名と、指し先の無い代名詞の対照（325 節、掲示板 #778・#779）を 1 回流す。既定は変えない。
python tools/kotoyui_pron_check_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core  # noqa: E402,F401
import i49zzzzz_small_loop as L  # noqa: E402

CASES = {
    "対照0 NOUN の品": (["甲「丙は表にある」"], "丙はどこ？"),
    "対照1 PRON の品": (["甲「己は表にある」"], "己はどこ？"),
    "対照2 指し先の無い代名詞": (["甲「それは裏にある」"], "丙はどこ？"),
    "対照3 直前に品": (["甲「丙を見た」", "甲「それは裏にある」"], "丙はどこ？"),
}


def observe(bot, lines, q):
    import spacy  # noqa: F401
    nlp = __import__("spacy").load("ja_ginza")
    t = L.F.open_talk(version=L.F.VERSION9)
    for ln in lines:
        t = L.F.hear(t, ln, bot.core.parse)
    saved = t["波"]["保存"]["行"]
    for ln in lines:
        bot.say(ln)
    r = bot.ask(q)
    return dict(行=lines, 問い=q, 品詞=[[(w.text, w.pos_) for w in nlp(ln)] for ln in lines], 問いの品詞=[(w.text, w.pos_) for w in nlp(q)],
                保存された行の数=len(saved), 保存=[dict(物=[n["句"] for n in s.get("ほかの名詞", [])], 場所=[p["表示"] for p in s.get("場所", [])]) for s in saved],
                返事=r["返事"], 種類=r["種類"], 保留の理由=r["保留の理由"], 候補=r.get("候補"), 根拠=r["根拠"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {k: observe(B.Bot(), ls, q) for k, (ls, q) in CASES.items()}
    b = B.Bot(core="刻み")
    for ln in ["丙は表にあった。", "甲「丙は裏にある」"]:
        b.say(ln)
    r = b.ask("丙はどこ？")
    res["時刻の核 例2 再取得"] = dict(返事=r["返事"], 種類=r["種類"], 保留の理由=r["保留の理由"], 候補=r.get("候補"), 状況=r.get("状況"))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for k, v in res.items():
        print(k, v["返事"], v["種類"], v["保留の理由"], v.get("保存された行の数"), v.get("保存"), [(c["場所"], c.get("印")) for c in v["候補"] or []],
              v.get("品詞"), v.get("問いの品詞"))


if __name__ == "__main__":
    main()
