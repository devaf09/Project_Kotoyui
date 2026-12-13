"""行を渡した直後に、不足が内部で観測できるかを見る（研究担当 #916、観測だけ、道具の中だけ）。

  python tools/kotoyui_after_line_run.py --input <仕様.json> --out <出力.json> --state-dir <P1・E1 の置き場>
仕様.json = {"例": [{"名": 名, "行": [行, ...]}, ...], "比べる問い": 文}。人が読んだ答え・期待は入れない（入っていたら止まる）。
例ごと・群ごと（P / E。349 節の保存状態の写し）に、行を 1 つずつ渡し、渡すたびに次を記録する（問いは入れない）:
  入口の側（内部で生じた物）: say が返した物、BOT の状態の変化（持ち越し・今日の台本）、経験の読み出しの前後で状態が同じか。
  読み取りの側（道具が既存の部品で読んだ物。BOT の状態は変えない）: 出来事の控え（述語と付いた名詞）、
    覚えている「基準を要る語」がその行に出たか・基準（「の」で係る語）が付いているか、不足（基準なしで出た語）、
    不足が在る時の 1 つ前の行の候補（357 節の並べ方）、自分の聞き返しが出ているか（問いが無いので出ない）。
  この 2 つは分ける。読み取りの側に出ても、内部で信号が生じた事には数えない。
比べる問い: 別の写しで、同じ行を渡した後に 1 度だけ問う。核は「語の性質」（349 節）と「語の性質＋前の行＋答え直し」（359 節）。
状態ファイルは書き換えない（前後の sha256）。手で置いた値: 無し（並べ方だけ）。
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
import i49zzzzz_event_note as N  # noqa: E402
import kotoyui_base_candidate_run as C  # noqa: E402
import kotoyui_bot as B  # noqa: E402
import kotoyui_prev_base_core as PB  # noqa: E402
import kotoyui_word_base_core as W  # noqa: E402

GROUPS = ("P", "E")
CORES = (W.NAME, PB.NAME2)
NO_SIGNAL = "無し（行を渡した時、入口は計算しない）"


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_line(i, lines, words, parse):
    """読み取りの側（状態を変えない）。"""
    text = lines[i - 1]
    toks = parse(text)
    note = N.note(i, text, parse)
    seen = [dict(語=w, 基準=b) for w in sorted(words) for b in W.based(toks, w)]
    lack = [x["語"] for x in seen if x["基準"] is None]
    d, s = C.line_candidates(i - 1, lines[i - 2], parse) if lack and i >= 2 else ([], [])
    return dict(控え=[dict(原形=p["原形"], 名詞=[dict(句=x["句"], 係り方=x["係り方"], 助詞=x["助詞"]) for x in p["名詞"]]) for p in note["述語"]],
                基準を要る語の出方=seen, 不足=lack, 前の行の候補=d + s, 自分の聞き返し="無し（問いが無いので出ない）")


def run(spec, parse, state_dir):
    assert set(spec) == {"例", "比べる問い"}, sorted(spec)
    paths = {g: os.path.join(state_dir, g + "1.json") for g in GROUPS}
    before = {g: sha(paths[g]) for g in GROUPS}
    rows = []
    for ex in spec["例"]:
        assert set(ex) <= {"名", "行"}, ex
        per = {}
        for g in GROUPS:
            bot = B.Bot.load(paths[g], parse=parse)
            words = sorted(bot.mind.get("基準を要る語", {}))
            steps = []
            for i, line in enumerate(ex["行"], 1):
                st0 = json.dumps(bot.state(), ensure_ascii=False, sort_keys=True)
                got = bot.say(line)
                st1 = bot.state()
                bot.experience()
                st2 = json.dumps(bot.state(), ensure_ascii=False, sort_keys=True)
                old = json.loads(st0)
                steps.append(dict(行=i, 入口=dict(返した物=got, 持ち越しが変わった=old["持ち越し"] != st1["持ち越し"],
                                                今日の台本に足された数=len(st1["今日"]) - len(old["今日"]), 信号=NO_SIGNAL,
                                                経験の読み出しで状態が変わった=json.dumps(st1, ensure_ascii=False, sort_keys=True) != st2),
                                  読み取り=read_line(i, ex["行"], words, parse)))
            ask = {}
            for core in CORES:
                st = B.Bot.load(paths[g], parse=parse)
                b = B.Bot(parse=parse, core=core, mind=st.mind, today=st.today, **({"keep": False} if core == PB.NAME2 else {}))
                for line in ex["行"]:
                    b.say(line)
                r = b.ask(spec["比べる問い"])
                ask[core] = dict(返事=r["返事"], 種類=r["種類"], 聞き返し=r["聞き返し"], 根拠=r["根拠"], 答え直し=r.get("答え直し"))
            per[g] = dict(覚えている語=words, 行ごと=steps, 比べる問い=ask)
        rows.append(dict(名=ex.get("名"), 行=ex["行"], 群ごと=per))
    return dict(読んだ状態=dict(sha256=before, 書き換えなし=before == {g: sha(paths[g]) for g in GROUPS}), 例=rows)


def brief(res):
    def one(v):
        return dict(行ごと=[dict(行=s["行"], 入口=[s["入口"]["返した物"], s["入口"]["持ち越しが変わった"], s["入口"]["経験の読み出しで状態が変わった"]],
                               不足=s["読み取り"]["不足"], 出方=[[x["語"], x["基準"]] for x in s["読み取り"]["基準を要る語の出方"]],
                               候補=[c["句"] for c in s["読み取り"]["前の行の候補"]],
                               控え=[[p["原形"], [x["句"] for x in p["名詞"]]] for p in s["読み取り"]["控え"]]) for s in v["行ごと"]],
                    比べる問い={c: [a["返事"], a["種類"]] for c, a in v["比べる問い"].items()})
    return dict(読んだ状態=res["読んだ状態"], 例=[dict(名=r["名"], 群ごと={g: one(v) for g, v in r["群ごと"].items()}) for r in res["例"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--state-dir", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8") as f:
        spec = json.load(f)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    res = run(spec, B._real_parse(), a.state_dir)
    out = dict(版=[W.VERSION, PB.VERSION2, B.VERSION, N.VERSION], コミット=head, 入力=dict(ファイル=os.path.basename(a.input), sha256=sha(a.input)), **res)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    sys.stdout.buffer.write((json.dumps(brief(res), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
