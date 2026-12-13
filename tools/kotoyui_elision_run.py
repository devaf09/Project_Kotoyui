"""話を移す行の後の省略文に、開いた問いがどう当たるかを見る（研究担当 #947・#948・#952、道具の中だけ、開発用の観測 1 回）。

  python tools/kotoyui_elision_run.py --input <仕様.json> --out <出力.json> --start <363 節の E.json>
仕様.json = {"前の行": [行], "例": [{"名", "元の問い", "間の行": [行], "省略", "補い"}], "確かめの問い": [文]}。期待は入れない。
例ごとに --start の独立した写しから、368 節の核 C（話題の控え）で:
  前の行 → 元の問い → ◇（外から与える発話の機会）→ ◇ で実際に尋ねた時だけ 間の行 → 省略 → ここで凍らせる（凍結）。
  凍結: 開いた問い（対象・行・解消・結びの判断）。元の問いの行に置かれた開いた問いの解消／未解決が主の採点の材料。
  支持した名（読み出し）: 結びの判断の最後の「見た行」の話題の候補のうち、名の組（各例の元の問いの主語を集めた物）と同じ物（363 節の same）。
    両方 / 1 つの名 / 不明（見た行が無い、または名の組と同じ候補が無い）/ 読出し口なし（結びの判断が無い）。根拠行 = 見た行。
  確かめの問い: 凍結までを通した別の写しで 1 つずつ問い、返事・種類・答え直しを記す。
  補い: 凍結までを通した別の写しで補いの行を渡し、渡す前と後の開いた問いを並べる（凍結の採点は変えない）。
  経験: 凍結までを通した別の写しで日を進め、増えた関係の経験（選ばれた形・選ばれなかった形）を記す（ファイルには書かない）。
--gate（373 節、研究担当 #956）: 確かめの問いを、同じ凍結までの写しで核 C と C＋答え直しの照合の両方で問い、経路・根拠行・最終回答・照合を並べる。
--raw（374 節、研究担当 #959）: 確かめの返事ごとに、循環の返事の根拠・見た行・語の性質の使用（答え直しの前の循環の返事と種類を含む）を写し、間の行と問いの解析も残す。読み出しだけ。
学習の既定・核は変えない。--start は書き換えない（前後の sha256）。
手で置いた値: 支持した名の 4 つの分け方、名の組を元の問いの主語から作る事、見るのは結びの判断の最後の 1 件。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)
import kotoyui_bot as B  # noqa: E402
import kotoyui_open_question_core as OQ  # noqa: E402
import kotoyui_open_relation_run as RR  # noqa: E402
import kotoyui_open_subject_run as SR  # noqa: E402
import kotoyui_prev_base_core as PB  # noqa: E402

MARK = RR.MARK


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def opens(bot):
    return bot.core.open_state(bot.mind, bot.today)


def upto(spec, ex, parse, start, core=OQ.NAME_C):
    """前の行 → 元の問い → ◇ →（尋ねた時だけ）間の行 → 省略。→ (bot, 成立, 経過)"""
    bot = SR.fresh(start, parse, core)
    log = RR.feed(bot, list(spec["前の行"]) + [ex["元の問い"], MARK])
    spoke = log[-1]["動き"] == OQ.SPEAK
    if spoke:
        log += RR.feed(bot, list(ex["間の行"]) + [ex["省略"]])
    return bot, spoke, log


def supported(o, names):
    why = o.get("結びの判断") or []
    if not why:
        return "読出し口なし", None
    last = why[-1]
    seen = last.get("見た行")
    if "主語" in last or seen is None:
        return "不明", seen
    cands = next(t["候補"] for t in last["話題の候補"] if t["行"] == seen)
    hit = [m for m in names if any(OQ.same(c, m) for c in cands)]
    return ("両方" if len(hit) >= 2 else hit[0] if hit else "不明"), seen


def path(r):
    """確かめの返事 → 使った経路・根拠行・最終回答（373 節）。"""
    g = r.get("答え直しの照合")
    if r.get("答え直し"):
        way = "答え直し"
    elif g and g["照合"] == "外れた":
        way = "照合で除き、語の性質の核のまま"
    else:
        way = "語の性質の核のまま"
    a = r.get("答え直し")
    return dict(経路=way, 根拠行=a and dict(元の行=a["元の行"], 解消の行=a["行"]), 照合=g, 最終回答=r["返事"], 種類=r["種類"])


RAW = ("根拠", "見た行", "語の性質の使用", "答え直し", "保留の理由", "聞き返し")


def run(spec, parse, start, gate=False, raw=False):
    assert set(spec) == {"前の行", "例", "確かめの問い"}, sorted(spec)
    for ex in spec["例"]:
        assert set(ex) <= {"名", "元の問い", "間の行", "省略", "補い"}, ex
    names = []
    for ex in spec["例"]:
        for m in OQ.subjects(parse(ex["元の問い"])):
            if m not in names:
                names.append(m)
    before = sha(start)
    n_q = len(spec["前の行"]) + 1
    rows = []
    for ex in spec["例"]:
        bot, spoke, log = upto(spec, ex, parse, start)
        row = dict(名=ex.get("名"), 成立=spoke, 経過=log)
        if spoke:
            frozen = opens(bot)
            o = next(x for x in frozen if x["行"] == n_q)
            name, seen = supported(o, names)
            asks = []
            for q in spec["確かめの問い"]:
                other, _, _ = upto(spec, ex, parse, start)
                r = other.ask(q)
                asks.append(dict(問い=q, 返事=r["返事"], 種類=r["種類"], 答え直し=r.get("答え直し"), 保留の理由=r.get("保留の理由")))
                if raw:
                    asks[-1]["記録"] = {k: r.get(k) for k in RAW}
                    asks[-1]["記録"]["問いの解析"] = parse(q)
            if raw:
                row["間の行の解析"] = [parse(x) for x in ex["間の行"]]
            if gate:
                row["確かめ_核ごと"] = {}
                for core in (OQ.NAME_C, OQ.NAME_CG):
                    rs = []
                    for q in spec["確かめの問い"]:
                        other, _, _ = upto(spec, ex, parse, start, core)
                        rs.append(dict(問い=q, **path(other.ask(q))))
                    row["確かめ_核ごと"][core] = rs
            sup = None
            if ex.get("補い"):
                other, _, _ = upto(spec, ex, parse, start)
                pre = opens(other)
                other.say(ex["補い"])
                post = opens(other)
                sup = dict(行=ex["補い"], 前=pre, 後=post, 変わった=pre != post)
            other, _, _ = upto(spec, ex, parse, start)
            k0 = len(other.mind.get(PB.KEEP, []))
            other.next_day()
            row.update(凍結=frozen, 元の問い=dict(対象=o["対象"], 解消=o["解消"], 結びの判断=o.get("結びの判断")),
                       支持した名=name, 根拠行=seen, 確かめ=asks, 補い=sup, 増えた経験=other.mind.get(PB.KEEP, [])[k0:])
        rows.append(row)
    return dict(始めの状態=dict(sha256=before, 書き換えなし=before == sha(start)), 名の組=names, 例=rows)


def brief(res):
    def one(r):
        if not r["成立"]:
            return dict(名=r["名"], 成立=False)
        o = r["元の問い"]
        return dict(名=r["名"], 発話=[s.get("発話") for s in r["経過"] if s["入力"] == MARK],
                    対象=o["対象"], 解消=o["解消"] and [o["解消"]["基準"], o["解消"]["行"]] or "未解決",
                    支持した名=r["支持した名"], 根拠行=r["根拠行"],
                    確かめ=[[a["問い"], a["返事"], a["種類"]] for a in r["確かめ"]],
                    補いで変わった=r["補い"] and r["補い"]["変わった"], 増えた経験=len(r["増えた経験"]),
                    **({"確かめ_核ごと": {c: [[a["問い"], a["経路"], a["根拠行"] and a["根拠行"]["元の行"], a["最終回答"], a["照合"] and a["照合"]["照合"]] for a in v]
                                         for c, v in r["確かめ_核ごと"].items()}} if "確かめ_核ごと" in r else {}))
    return dict(始めの状態=res["始めの状態"], 名の組=res["名の組"], 例=[one(r) for r in res["例"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--raw", action="store_true", help="374 節: 確かめの返事の記録（循環の根拠・見た行・語の性質の使用など）と、間の行・問いの解析を残す")
    ap.add_argument("--gate", action="store_true", help="373 節: 確かめの問いを C と C＋答え直しの照合の両方で問い、核ごとに並べる")
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(spec, B._real_parse(), a.start, a.gate, a.raw)
    out = dict(版=[OQ.VERSION2, "話題の控え（368 節の核 C）", PB.VERSION2, B.VERSION], コミット=head,
               入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(brief(res), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
