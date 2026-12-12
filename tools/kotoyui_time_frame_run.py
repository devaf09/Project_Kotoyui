"""時間の枠の受け継ぎの診断（347 節、掲示板 #861）。道具の中だけ、本体・既定は変えない。実行済みの出来事だけ。
枠の決まり（測る前に固定）:
  始まり: 時点の語（342 節の決まり）を持つ文は、所在の組の有無に関わらず、その語を今の枠にする。
  終わり: 次に時点の語を持つ文が来た所で、枠はその文の語に替わる。会話の終わりまで替わらなければ続く。
  時点の語を持たない所在の組は、その時の枠を受け継ぐ（受け継いだ行を記録）。
今の問い: 346 節の読みに、組の時点（自分の語 か 受け継いだ枠）を使う。今と同じ扱いの語 = 今・今日（手で置いた値）。
  ① 時点が今と同じ扱いの組（場所が 1 つならそれ、2 つ以上なら保留）② 今でない時点の組を除く ③ 残りの最後。否定・予定の形は除く。
昨日の問い: 時点が 昨日 の組（場所が 1 つならそれ）。
比べ: 枠を受け継がない読み（346 節）と、最初の枠を会話の終わりまで付け続ける読み（永久）。
python tools/kotoyui_time_frame_run.py --out 記録.json"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kotoyui_bot as B  # noqa: E402
import kotoyui_time_combo_run as TC  # noqa: E402
import kotoyui_time_match_run as TM  # noqa: E402
import kotoyui_time_now_run as TN  # noqa: E402

ITEM = "丙"
NOWISH = ("今", "今日")   # 手で置いた値: 今と同じ扱いの時点の語
QS = {"今": "丙は今どこ？", "昨日": "丙は昨日どこにあった？"}
CASES = {"A": (["昨日の報告です。", "丙は裏にあった。"], {"今": (None, []), "昨日": ("裏", [2])}),
         "B": (["昨日の報告です。", "丙は裏にあった。", "今日は丙を表に入れた。"], {"今": ("表", [3]), "昨日": ("裏", [2])}),
         "C": (["昨日の報告です。", "丙は裏にあった。", "今日の話に戻ります。", "丙は表にある。"], {"今": ("表", [4]), "昨日": ("裏", [2])})}


def framed(nlp, parse, lines, mode):
    """mode: 受け継ぐ / 受け継がない / 永久。→ 組の一覧（各組に 時点 と 受け継ぎ元の行）。"""
    rows, frame, first = [], None, None
    for n, ln in enumerate(lines, 1):
        tw = TM.times(nlp, ln)
        if tw:
            frame = (tw, n)
            first = first or (tw, n)
        for r in TC.rows_all(nlp, parse, ln, n):
            r = dict(r, 自分の時点=r["時点"], 受け継ぎ元=None)
            if not r["時点"]:
                src = {"受け継ぐ": frame, "受け継がない": None, "永久": first}[mode]
                if src:
                    r["時点"], r["受け継ぎ元"] = src
            rows.append(r)
    return rows


def ok_rows(rows):
    return [r for r in rows if ITEM in r["物の欄"] and not r["場所が時点の語"] and not r["疑問"] and not r["否定"] and not r["予定の形"]]


def ask_now(rows):
    ok = ok_rows(rows)
    now = [r for r in ok if any(t in NOWISH for t in r["時点"])]
    if now:
        a, kind, rr = TN.pick(now)
        return dict(答え=a, 種類=kind, 根拠の行=rr, 根拠="今と同じ扱いの時点")
    rest = [r for r in ok if not r["時点"]]
    if not rest:
        return dict(答え=None, 種類="答え無し", 根拠の行=[], 根拠="無し（今でない時点の組は除いた）")
    last = max(r["行"] for r in rest)
    a, kind, rr = TN.pick([r for r in rest if r["行"] == last])
    return dict(答え=a, 種類=kind, 根拠の行=rr, 根拠="残りの最後")


def ask_at(rows, word):
    hit = [r for r in ok_rows(rows) if word in r["時点"]]
    a, kind, rr = TN.pick(hit)
    return dict(答え=a, 種類=kind, 根拠の行=rr, 根拠=f"時点 {word} の組")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import spacy
    nlp = spacy.load("ja_ginza")
    parse = B._real_parse()
    res = dict(設定=dict(版=B.VERSION, 問い=QS, 手で置いた値=dict(MARK=TM.M.MARK, NOWISH=NOWISH)), 問いの時点={q: TM.times(nlp, s) for q, s in QS.items()}, 条件={}, 数={})
    hits = {m: 0 for m in ("受け継ぐ", "受け継がない", "永久")}
    for name, (lines, exp) in CASES.items():
        out = dict(行=lines, 行の時点={n: TM.times(nlp, ln) for n, ln in enumerate(lines, 1)})
        for mode in hits:
            rows = framed(nlp, parse, lines, mode)
            ans = {"今": ask_now(rows), "昨日": ask_at(rows, "昨日")}
            ok = {q: (ans[q]["答え"], ans[q]["根拠の行"]) == exp[q] for q in QS}
            hits[mode] += sum(ok.values())
            out[mode] = dict(組=[(r["行"], r["場所"], r["自分の時点"], r["時点"], r["受け継ぎ元"]) for r in rows if ITEM in r["物の欄"]],
                             全部の組=[(r["行"], r["物の欄"], r["場所"]) for r in rows], 答え=ans, 合う=ok)
        out["期待"] = exp
        res["条件"][name] = out
    res["数"] = {m: f"{v} / {2 * len(CASES)}" for m, v in hits.items()}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print("問いの時点", res["問いの時点"])
    for name, v in res["条件"].items():
        print(name, v["行の時点"], "期待", v["期待"])
        for mode in hits:
            x = v[mode]
            print("  ", mode, "組", x["組"], "全部の組", x["全部の組"])
            print("     ", {q: (y["答え"], y["根拠の行"], y["根拠"]) for q, y in x["答え"].items()}, "合う", x["合う"])
    print("数", res["数"])


if __name__ == "__main__":
    main()
