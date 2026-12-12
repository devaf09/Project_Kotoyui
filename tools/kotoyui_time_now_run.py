"""印の無い報告を「今」の根拠にできるかの診断（344 節、掲示板 #852）。観測だけ、本体・既定・回答は変えない。
「今」の問いへの読み（道具の中だけ）:
  1. 時点の語 今 が付いた丙の組が有れば、それを使う（343 節の照合。根拠 = 時点の語の一致）。
  2. 無ければ、時点の語が無く、述語が過去の形でない（文の根の述語に助動詞 た が付かない）丙の組を使う（根拠 = 文の形）。
  3. どちらも無ければ答え無し。場所が 2 つ以上なら保留。後に読んだ行だから、では選ばない。
比べに「単に最後の行」の答えと、今の通常入口（循環）の答えを並べる。時刻の数値は使わない。行の番号は受け取った位置。
python tools/kotoyui_time_now_run.py --out 記録.json [--set 345]（345 節: 決まりを足さずに反証 3 つ）"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_core as T  # noqa: E402
import kotoyui_time_match_run as TM  # noqa: E402

ITEM, Q = "丙", "丙は今どこ？"
# 名前 → (行の並び, 期待の答え, 期待の根拠の行)。研究担当 #852 の材料（場所は記号）
CASES = {"1・順": (["丙は表にある。", "さっきまで丙は裏にあった。"], "表", [1]),
         "1・逆順": (["さっきまで丙は裏にあった。", "丙は表にある。"], "表", [2]),
         "2": (["丙は今、表にある。", "丙は裏にあった。"], "表", [1]),
         "3": (["昨日の報告です。", "丙は裏にあった。"], None, []),
         "4": (["丙は今、表にある。", "丙を裏に入れる予定です。"], "表", [1])}
# 345 節（研究担当 #855）: 決まりを足さずに通す反証 3 つ
CASES2 = {"A": (["丙は表にある。", "丙を裏に入れる予定です。"], "表", [1]),
          "B": (["丙は表にあった。", "丙を裏に入れた。"], "裏", [2]),
          "C": (["丙は表にあった。", "丙を裏に入れなかった。"], "表", [1])}


def past(nlp, line):
    doc = nlp(line)
    roots = [t for t in doc if t.dep_ == "ROOT"]
    return any(c.dep_ == "aux" and c.lemma_ == "た" for r in roots for c in r.children)


def pick(rows):
    places = sorted({r["場所"] for r in rows})
    if not places:
        return None, "答え無し", []
    if len(places) > 1:
        return None, "保留", sorted({r["行"] for r in rows})
    return places[0], "答え", sorted({r["行"] for r in rows})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--set", default="344", choices=["344", "345"])
    a = ap.parse_args()
    cases = CASES if a.set == "344" else CASES2
    import spacy
    nlp = spacy.load("ja_ginza")
    parse = B._real_parse()
    res = dict(設定=dict(版=B.VERSION, 問い=Q, 手で置いた値=dict(MARK=TM.M.MARK), 決まり=["今の語の一致", "無印かつ過去の形でない"]),
               問いの時点=TM.times(nlp, Q), 条件={})
    for name, (lines, exp, exp_rows) in cases.items():
        rows = []
        for n, ln in enumerate(lines, 1):
            for r in TM.rows_of(nlp, parse, ln, n):
                r["過去の形"] = past(nlp, ln)
                rows.append(r)
        saved = []
        for n, ln in enumerate(lines, 1):
            tl = TM.T.L.F.hear(TM.T.L.F.open_talk(version=TM.T.L.F.VERSION9), ln, parse)
            saved += [dict(行=n, 物の欄=[x["句"] for x in r.get("ほかの名詞") or []], 場所=[p["表示"] for p in r.get("場所") or []],
                           否定=r.get("否定"), 疑問=r.get("疑問"), 述語=r.get("述語") or r.get("原形"), 過去の形=past(nlp, ln))
                      for r in tl["波"]["保存"]["行"]]
        mine = [r for r in rows if ITEM in r["物の欄"] and not r["場所が時点の語"]]
        marked = [r for r in mine if "今" in r["時点"]]
        plain_now = [r for r in mine if not r["時点"] and not r["過去の形"]]
        if marked:
            ans, kind, basis_rows = pick(marked)
            basis = "時点の語の一致（今）"
        else:
            ans, kind, basis_rows = pick(plain_now)
            basis = "文の形（無印・過去の形でない）" if plain_now else "無し"
        last = [r for r in mine if r["行"] == max([x["行"] for x in mine], default=0)]
        b = B.Bot(core="循環")
        for ln in lines:
            b.say(ln)
        res["条件"][name] = dict(行=lines, 保存の行=saved, 残った候補=[(r["行"], r["場所"]) for r in (marked or plain_now)], 組=rows, 答え=ans, 種類=kind, 根拠の行=basis_rows, 根拠の種類=basis,
                                期待=exp, 期待の根拠の行=exp_rows, 合う=(ans == exp and basis_rows == exp_rows),
                                最後の行の答え=pick(last)[0], 循環の答え=b.ask(Q)["返事"],
                                過去と記録した組=[(r["行"], r["場所"]) for r in mine if r["過去の形"] or (r["時点"] and "今" not in r["時点"])])
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print("問いの時点", res["問いの時点"])
    for k, v in res["条件"].items():
        print(k, "期待", (v["期待"], v["期待の根拠の行"]), "答え", (v["答え"], v["種類"], v["根拠の行"], v["根拠の種類"]), "合う", v["合う"],
              "最後の行", v["最後の行の答え"], "循環", v["循環の答え"], "過去の組", v["過去と記録した組"])
        print("   組", [(r["行"], r["物の欄"], r["場所"], r["時点"], r["過去の形"]) for r in v["組"]], "残った候補", v["残った候補"])
        print("   保存の行", [(r["行"], r["物の欄"], r["場所"], r["否定"], r["疑問"], r["述語"], r["過去の形"]) for r in v["保存の行"]])
    print("合う数", sum(v["合う"] for v in res["条件"].values()), "/", len(res["条件"]))


if __name__ == "__main__":
    main()
