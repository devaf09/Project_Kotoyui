"""束を 1 つずつ外して確かめる（完成の道 8。docs/completion_track.md の 道 8）。

  python tools/kotoyui_loop2_lobo.py <束のフォルダ>… [--out 表.json] [--only 名,名] [--no-learn] [--keep フォルダ]

束 X ごとに、次をする。
  1. X を除いた束から、覚えた例を作る（tools/kotoyui_loop2_learn.py）。
  2. 教えた例（examples/loop2/teach）と合わせて、板を作る（tools/kotoyui_loop2_teach.py）。
  3. その板で X を流し（tools/kotoyui_loop2_run.py）、採点する（tools/kotoyui_loop2_score.py）。
X の物語も、X の人の読みも、X を読む板には入らない。だから、覚えた例の効き目を、まだ見ていない束で見積もれる。
ただし、解析の直し・手がかりの作り方・核の読み方は、開いた束を見て作った物なので、その分は高めに出る（独立した試験ではない）。
--no-learn: 覚えた例を足さない板（教えた例だけ）で、同じ束を流す（比べる相手）。--keep: 束ごとの結果・採点・板を、そのフォルダに書く。
出力: 束ごとの {決着する物語の一周, 決着する物語の数, 一周した物語, 物語の数, 合った問い, 問いの数, 誤った確定, 慎重な外れ, 対照の仮の答え, 合格, 一周しなかった物語} と、計。
乱数なし。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "intervention"))
sys.path.insert(0, HERE)

import kotoyui_loop2_learn as LN  # noqa: E402
import kotoyui_loop2_run as RUN  # noqa: E402
import kotoyui_loop2_score as SC  # noqa: E402
import kotoyui_loop2_teach as TE  # noqa: E402
import kotoyui_loop_core2 as C2  # noqa: E402
import kotoyui_report_reader as R  # noqa: E402
import kotoyui_role_board as RB  # noqa: E402

KEYS = ("決着する物語の一周", "決着する物語の数", "一周した物語", "物語の数", "合った問い", "問いの数", "誤った確定", "慎重な外れ", "対照の仮の答え")


def memo_parse(parse):
    """同じ文を 2 度解析しない口。"""
    seen = {}

    def run(text):
        if text not in seen:
            seen[text] = parse(text)
        return [tuple(t) for t in seen[text]]
    return run


def tag_of(folder):
    return os.path.basename(os.path.normpath(folder))


def one(parse, role_board, teach_rows, base_boards, folders, held, learn=True, keep=None, kinds=(LN.REPORT, LN.REPLY), with_acts=True):
    """束 held を外して板を作り、held を流して採点する。→ まとめ。base_boards = 教えた例だけで作った板（覚えた例を作る時に、問いの物を読むのに使う）。"""
    if learn:
        base = R.Reader(parse, base_boards, role_board)
        learned = LN.as_rows(LN.learn_folders(base, [f for f in folders if f != held], kinds, with_acts))
        boards, bad = TE.build_boards(R.Reader(parse, None, role_board), teach_rows, learned)
    else:
        learned, boards, bad = [], base_boards, []
    result, detail = RUN.run_folder(C2.Core(reader=R.Reader(parse, boards, role_board)), held)
    sc = SC.score(held, result, parse)
    if keep:
        os.makedirs(keep, exist_ok=True)
        for name, obj in (("result", result), ("detail", detail), ("score", sc), ("boards", boards)):
            with open(os.path.join(keep, "%s_%s.json" % (tag_of(held), name)), "w", encoding="utf-8", newline="\n") as f:
                json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=True)
    m = sc["まとめ"]
    row = {k: m[k] for k in KEYS}
    row.update(合格=m["合格"], 一周しなかった物語=[n for n, s in sc["物語"].items() if not s["一周"]], 覚えた行=len(learned), 合わなかった印=len(bad))
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--teach", default=os.path.join(ROOT, "examples", "loop2", "teach"))
    ap.add_argument("--only", help="外す束の名（, 区切り）。無ければ全部")
    ap.add_argument("--no-learn", action="store_true")
    ap.add_argument("--kinds", default="%s,%s" % (LN.REPORT, LN.REPLY), help="覚える行の種類（報告,返事）")
    ap.add_argument("--no-acts", action="store_true", help="返事の行も、句の札だけを覚える")
    ap.add_argument("--keep")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    parse = memo_parse(R.make_parse())
    role_board = RB.load(R.ROLE_BOARD) if os.path.exists(R.ROLE_BOARD) else None
    teach_rows = TE.load_teach(a.teach)
    base_boards, _ = TE.build_boards(R.Reader(parse, None, role_board), teach_rows)
    only = set(a.only.split(",")) if a.only else None
    table, total = {}, dict.fromkeys(KEYS, 0)
    for held in a.folders:
        if only and tag_of(held) not in only:
            continue
        row = one(parse, role_board, teach_rows, base_boards, a.folders, held, learn=not a.no_learn, keep=a.keep, kinds=tuple(a.kinds.split(",")), with_acts=not a.no_acts)
        table[tag_of(held)] = row
        for k in KEYS:
            total[k] += row[k]
        print("%-8s 決着 %d/%d 一周 %2d/%d 問い %3d/%3d 誤確 %2d 慎重 %2d 対照仮 %d %s 覚えた行 %d  外れ: %s" % (
            tag_of(held), row["決着する物語の一周"], row["決着する物語の数"], row["一周した物語"], row["物語の数"], row["合った問い"], row["問いの数"],
            row["誤った確定"], row["慎重な外れ"], row["対照の仮の答え"], "合格" if row["合格"] else "不合格", row["覚えた行"], " ".join(row["一周しなかった物語"])), flush=True)
    total["合格した束"] = sum(1 for r in table.values() if r["合格"])
    print("計       決着 %d/%d 一周 %d/%d 問い %d/%d 誤確 %d 慎重 %d 合格 %d/%d" % (
        total["決着する物語の一周"], total["決着する物語の数"], total["一周した物語"], total["物語の数"], total["合った問い"], total["問いの数"],
        total["誤った確定"], total["慎重な外れ"], total["合格した束"], len(table)))
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(dict(束=table, 計=total, 覚えた例を足した=not a.no_learn), f, ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
