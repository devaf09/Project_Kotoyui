"""「今」の所在の組み合わせの読み（346 節、掲示板 #857・#858）。道具の中だけの診断、本体・既定は変えない。
丙の所在の組（保存の行から）について:
  除外: 否定の印が付いた組（既存の否定の欄）、予定の形の組（335 節の構造: 述語が acl で、係り先が文の根）。
  ① 時点の語 今 の付いた組が有ればそれ（根拠 = 今の印）。
  ② 無ければ、今でない時点の語（さっき 等）の付いた組を除く（根拠に「時点の印で除外」を記録）。
  ③ 残りの最後の組（根拠 = 残りの最後）。無ければ答え無し。①で場所が 2 つ以上なら保留。
時点の語は 342 節の決まり（副詞可能・nmod の子なし）。比べに循環の答えも並べる。
python tools/kotoyui_time_combo_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_bot as B  # noqa: E402
import i49zzzzz_shiori_observe as O  # noqa: E402
import kotoyui_time_match_run as TM  # noqa: E402
import kotoyui_time_now_run as TN  # noqa: E402

ITEM, Q = "丙", "丙は今どこ？"
COUNTER = {"望んだ": (["丙は表にある。", "丙を裏に入れることを望んだ。"], "表", [1])}   # 研究担当 #858 の反証（8 条件とは別）


def rows_all(nlp, parse, line, n):
    tl = TM.T.L.F.hear(TM.T.L.F.open_talk(version=TM.T.L.F.VERSION9), line, parse)
    words = {w["位置"]: w for w in O.word_table(parse(line))}
    tw = TM.times(nlp, line)
    out = []
    for r in tl["波"]["保存"]["行"]:
        w = words.get(r.get("述語の位置")) or {}
        head = words.get(w.get("係り先の位置")) or {}
        plan = w.get("依存ラベル") == "acl" and head.get("依存ラベル") == "ROOT"
        for pl in [p["表示"] for p in r.get("場所") or []]:
            out.append(dict(行=n, 物の欄=[x["句"] for x in r.get("ほかの名詞") or []], 場所=pl, 時点=tw, 否定=bool(r.get("否定")),
                            疑問=bool(r.get("疑問")), 予定の形=plan, 述語の係り=w.get("依存ラベル"), 外側=head.get("原形"),
                            外側の係り=head.get("依存ラベル"), 場所が時点の語=pl in tw))
    return out


def read_now(rows):
    mine = [r for r in rows if ITEM in r["物の欄"] and not r["場所が時点の語"] and not r["疑問"]]
    ex = dict(否定で除外=[(r["行"], r["場所"]) for r in mine if r["否定"]],
              予定の形で除外=[(r["行"], r["場所"]) for r in mine if r["予定の形"] and not r["否定"]])
    ok = [r for r in mine if not r["否定"] and not r["予定の形"]]
    now = [r for r in ok if "今" in r["時点"]]
    if now:
        a, kind, rows_ = TN.pick(now)
        return dict(答え=a, 種類=kind, 根拠の行=rows_, 根拠="今の印", **ex, 時点の印で除外=[])
    other = [r for r in ok if r["時点"]]
    ex["時点の印で除外"] = [(r["行"], r["場所"], r["時点"]) for r in other]
    rest = [r for r in ok if not r["時点"]]
    if not rest:
        return dict(答え=None, 種類="答え無し", 根拠の行=[], 根拠="無し", **ex)
    last = max(r["行"] for r in rest)
    a, kind, rows_ = TN.pick([r for r in rest if r["行"] == last])
    return dict(答え=a, 種類=kind, 根拠の行=rows_, 根拠="残りの最後", **ex)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import spacy
    nlp = spacy.load("ja_ginza")
    parse = B._real_parse()
    groups = {"既存": {**{f"344・{k}": v for k, v in TN.CASES.items()}, **{f"345・{k}": v for k, v in TN.CASES2.items()}},
              "反証": COUNTER}
    res = dict(設定=dict(版=B.VERSION, 問い=Q, 手で置いた値=dict(MARK=TM.M.MARK)), 既存={}, 反証={}, 数={})
    for g, cases in groups.items():
        for name, (lines, exp, exp_rows) in cases.items():
            rows = [r for n, ln in enumerate(lines, 1) for r in rows_all(nlp, parse, ln, n)]
            got = read_now(rows)
            b = B.Bot(core="循環")
            for ln in lines:
                b.say(ln)
            res[g][name] = dict(行=lines, 組=rows, 読み=got, 期待=exp, 期待の根拠の行=exp_rows,
                                合う=(got["答え"] == exp and got["根拠の行"] == exp_rows), 循環の答え=b.ask(Q)["返事"])
        res["数"][g] = f'{sum(v["合う"] for v in res[g].values())} / {len(res[g])}'
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    for g in groups:
        for k, v in res[g].items():
            r = v["読み"]
            print(g, k, "期待", (v["期待"], v["期待の根拠の行"]), "答え", (r["答え"], r["種類"], r["根拠の行"], r["根拠"]), "合う", v["合う"],
                  "循環", v["循環の答え"], "否定で除外", r["否定で除外"], "予定の形で除外", r["予定の形で除外"], "時点の印で除外", r["時点の印で除外"])
            print("   組", [(x["行"], x["場所"], x["時点"], x["否定"], x["予定の形"], x["述語の係り"], x["外側"], x["外側の係り"]) for x in v["組"]])
        print("数", g, res["数"][g])


if __name__ == "__main__":
    main()
