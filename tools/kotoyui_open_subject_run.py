"""開いた問いに、別の主語や話題の切り替えを含む返事が来た時の当て方を見る（研究担当 #922 の次回用・#928、道具の中だけ、開発用の比較 1 回）。

  python tools/kotoyui_open_subject_run.py --input <仕様.json> --out <出力.json> --start <363 節の E.json> [--compare]
--compare（366 節、#931）: 同じ例を、核「…＋関係の経験」（v0.2、旧）と「…＋句の名」（v0.3、新）の両方で通し、核ごとに並べる。
--topic（368 節、#937）: 同じ例を、A = v0.2（今の当て方）、B = 最後の名詞、C = 話題の控え の 3 つの核で通し、核ごとに並べる。
367 節（#934）で足した物（どれも無くてもよい。無ければ 365・366 節と同じ動き）:
  例の "保存を切る写しも": true … 同じ入力を、関係の経験を残さない写し（keep=False）でも通し、「（名）・保存なし」として並べる。
  仕様の "翌日": {"名": 名, "入力": [行 か "◇"]} … 例ごとに日を進めた後の写しへ、そのまま渡して、開いた問い（候補と支持）と ◇ の発話を記す。
    比べる為に、--start の写しにも同じ翌日を渡した行「始め」を足す。翌日の測定からは保存しない（ファイルに書かない）。
仕様.json = {"例": [{"名": 名, "行": [行], "返事": [行]}], "確かめの問い": 文}。期待は入れない。
例ごとに --start の独立した写しから始める（核は「語の性質＋開いた問い＋関係の経験」のまま、修正しない）:
  行 → ◇（外から与える発話の機会）→ ◇ で実際に尋ねた時だけ返事の行を順に渡す（尋ねなければ未成立と記し、返事は渡さない）。
  行の後は開いた問い（対象・行・語・候補と支持・尋ねた・解消）を、◇ では動きと発話を記す。
  別の写しで同じ流れを通した後に「確かめの問い」を 1 度だけ問い、返事・種類・答え直し（基準と、どの行で解消したか）を記す。
  元の写しは日を進め、保存した経験（基準の選ばれ方）が何件増えたかを記す（ファイルには書かない）。
--start のファイルは書き換えない（前後の sha256）。手で置いた値: 無し（並べ方だけ）。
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
import kotoyui_prev_base_core as PB  # noqa: E402

MARK = RR.MARK


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def fresh(start, parse, core, keep=True):
    st = B.Bot.load(start, parse=parse)
    bot = B.Bot(parse=parse, core=core, mind=st.mind, today=st.today, keep=keep)
    bot.days = getattr(st, "days", 1)
    return bot


def flow(bot, ex):
    log = RR.feed(bot, list(ex["行"]) + [MARK])
    spoke = log[-1]["動き"] == OQ.SPEAK
    if spoke:
        log += RR.feed(bot, list(ex["返事"]))
    return log, spoke


def run(spec, parse, start, core=OQ.NAME2):
    assert set(spec) in ({"例", "確かめの問い"}, {"例", "確かめの問い", "翌日"}), sorted(spec)
    for ex in spec["例"]:
        assert set(ex) <= {"名", "行", "返事", "保存を切る写しも"}, ex
    nxt = spec.get("翌日")
    before = sha(start)
    rows = []
    for ex in spec["例"]:
        for keep in ((True, False) if ex.get("保存を切る写しも") else (True,)):
            bot = fresh(start, parse, core, keep)
            n0 = len(bot.mind.get(PB.KEEP, []))
            log, spoke = flow(bot, ex)
            other = fresh(start, parse, core, keep)
            flow(other, ex)
            r = other.ask(spec["確かめの問い"])
            bot.next_day()
            added = bot.mind.get(PB.KEEP, [])[n0:]
            row = dict(名=ex.get("名") if keep else f"{ex.get('名')}・保存なし", 成立=spoke, 経過=log,
                       確かめ=dict(返事=r["返事"], 種類=r["種類"], 答え直し=r.get("答え直し"), 保留の理由=r.get("保留の理由"), 開いた問い=r.get("開いた問い")),
                       増えた経験=added)
            if nxt:
                row["翌日"] = RR.feed(bot, list(nxt["入力"]))
            rows.append(row)
    if nxt:
        rows.append(dict(名="始め", 成立=None, 経過=[], 確かめ=None, 増えた経験=[], 翌日=RR.feed(fresh(start, parse, core), list(nxt["入力"]))))
    return dict(始めの状態=dict(sha256=before, 書き換えなし=before == sha(start)), 例=rows)


def brief(res):
    def op(o):
        return [[x["対象"], x["行"], "尋ねた" if x["尋ねた"] else "まだ", x["解消"] and [x["解消"]["基準"], x["解消"]["行"]] or "未解決"] for x in o]

    def day2(log):
        rows = [s for s in log if s["入力"] == "行"]
        return dict(支持=[[[c["句"], c["支持"]] for c in x["候補と支持"]] for x in rows[-1]["開いた問い"]] if rows else [],
                    発話=[[s.get("動き"), s.get("発話")] for s in log if s["入力"] == MARK])

    def one(r):
        d = dict(名=r["名"], 成立=r["成立"], 経過=[[s["入力"], s.get("動き"), s.get("発話"), op(s["開いた問い"])] for s in r["経過"]],
                 確かめ=r["確かめ"] and [r["確かめ"]["返事"], r["確かめ"]["種類"], r["確かめ"]["答え直し"]], 増えた経験=r["増えた経験"])
        if "翌日" in r:
            d["翌日"] = day2(r["翌日"])
        return d
    return dict(始めの状態=res["始めの状態"], 例=[one(r) for r in res["例"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--topic", action="store_true")
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    parse = B._real_parse()
    if a.compare or a.topic:
        cores = (OQ.NAME2, OQ.NAME_B, OQ.NAME_C) if a.topic else (OQ.NAME2, OQ.NAME3)
        res = {c: run(spec, parse, a.start, c) for c in cores}
        out = dict(版=[OQ.VERSION3, OQ.VERSION2, PB.VERSION2, OQ.W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), 核ごと=res)
        short = {c: brief(r) for c, r in res.items()}
    else:
        res = run(spec, parse, a.start)
        out = dict(版=[OQ.VERSION2, PB.VERSION2, OQ.W.VERSION, B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
        short = brief(res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(short, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
