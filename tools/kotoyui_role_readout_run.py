"""後から名指しされた名と、話題の行の控えの役割の対応を読み出す（研究担当 #943、道具の中だけ、読み出しだけ。開発用の観測 1 回）。

  python tools/kotoyui_role_readout_run.py --input <仕様.json> --out <出力.json> --start <363 節の E.json>
仕様.json = {"行": [行], "例": [{"名": 名, "間の行": [行], "明示": 行}]}。期待は入れない。
例ごとに --start の独立した写しから、368 節の核 C（話題の控え）で: 行 → ◇（外から与える発話の機会）→ ◇ で尋ねた時だけ 間の行 → 明示の行。
  明示の行を読む前に、開いた問い（対象・行・解消）と、間の行ごとの控えの候補（357 節の並べ方: 句・述語・係り方・助詞・経路・出現順）を写す。
  明示の行から、その行の主語（名指しされた名）と基準を読み、間の行の候補のうち名指しされた名と同じ物（363 節の same）の役割を「対応」として別の欄に並べる。
  明示の行を読んだ後の開いた問い（解消したか）も写す。
この道具の測定の間は、学習・保存・既定の変更はしない（日を進めない。その回の条件で、方針ではない）。手書きの対応の表は無い。--start は書き換えない（前後の sha256）。
手で置いた値: 出現順 = 句の頭の語が行の中で初めて出た位置（語の並びの番号）。名指し = 明示の行の主語（nsubj）。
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
import kotoyui_base_candidate_run as C  # noqa: E402
import kotoyui_bot as B  # noqa: E402
import kotoyui_open_question_core as OQ  # noqa: E402
import kotoyui_open_relation_run as RR  # noqa: E402
import kotoyui_word_base_core as W  # noqa: E402

MARK = RR.MARK


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def roles(n, text, parse):
    """間の行 → 控えの候補（役割と出現順つき）。"""
    toks = parse(text)
    d, s = C.line_candidates(n, text, parse)
    out = []
    for c in d + s:
        pos = next((t[0] for t in toks if t[2] in C.W.NOUNS and OQ.same(c["句"], t[1])), None)
        out.append(dict(句=c["句"], 述語=c["述語"], 係り方=c["係り方"], 助詞=c["助詞"], 経路=c["経路"], 出現順=pos))
    return out


def opens(bot):
    return [dict(対象=o["対象"], 行=o["行"], 尋ねた=o["尋ねた"] is not None, 解消=o["解消"]) for o in bot.core.open_state(bot.mind, bot.today)]


def run(spec, parse, start):
    assert set(spec) == {"行", "例"}, sorted(spec)
    for ex in spec["例"]:
        assert set(ex) <= {"名", "間の行", "明示"}, ex
    before = sha(start)
    rows = []
    for ex in spec["例"]:
        bot = RR.fresh(start, parse, True)
        bot = B.Bot(parse=parse, core=OQ.NAME_C, mind=bot.mind, today=bot.today, keep=True)
        log = RR.feed(bot, list(spec["行"]) + [MARK])
        spoke = log[-1]["動き"] == OQ.SPEAK
        row = dict(名=ex.get("名"), 成立=spoke)
        if spoke:
            n0 = len(spec["行"])
            for x in ex["間の行"]:
                bot.say(x)
            topics = [dict(行=n0 + i + 1, 文の番号=i + 1, 候補=roles(n0 + i + 1, x, parse)) for i, x in enumerate(ex["間の行"])]
            before_open = opens(bot)
            toks = parse(ex["明示"])
            named = OQ.subjects(toks)
            base = [b for w in sorted(bot.mind.get("基準を要る語", {})) for b in W.based(toks, w) if b]
            bot.say(ex["明示"])
            match = [dict(行=t["行"], **c) for t in topics for c in t["候補"] if any(OQ.same(c["句"], m) for m in named)]
            row.update(読む前の開いた問い=before_open, 話題の行の控え=topics, 名指し=named, 名指しの基準=base,
                       対応=match, 元の問いの対象と同じ=[m in [o["対象"] for o in before_open] for m in named],
                       読んだ後の開いた問い=opens(bot))
        rows.append(row)
    return dict(始めの状態=dict(sha256=before, 書き換えなし=before == sha(start)), 例=rows)


def brief(res):
    def one(r):
        if not r["成立"]:
            return dict(名=r["名"], 成立=False)
        return dict(名=r["名"], 名指し=r["名指し"], 元の問いの対象と同じ=r["元の問いの対象と同じ"],
                    控え=[[c["句"], c["述語"], c["係り方"], "".join(c["助詞"]) if isinstance(c["助詞"], list) else c["助詞"], c["出現順"]] for t in r["話題の行の控え"] for c in t["候補"]],
                    対応=[[c["句"], c["係り方"], "".join(c["助詞"]) if isinstance(c["助詞"], list) else c["助詞"], c["出現順"]] for c in r["対応"]],
                    解消=[[o["対象"], o["解消"] and o["解消"]["基準"]] for o in r["読んだ後の開いた問い"]])
    return dict(始めの状態=res["始めの状態"], 例=[one(r) for r in res["例"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(spec, B._real_parse(), a.start)
    out = dict(版=[OQ.VERSION2, "話題の控え（368 節の核 C）", B.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(brief(res), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
