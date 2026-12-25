"""物語のフォルダを、小さな認知循環 v0.2 の核に通す（完成の道。docs/completion_track.md の 2 節）。

  python tools/kotoyui_loop2_run.py <フォルダ> --out 結果.json [--detail 詳しい記録.json] [--boards 板.json]
フォルダの中の 物語.txt（tools/kotoyui_story.py の形。人の読み 物語.gold.json が並んでいる物だけ）を名前の順に読み、物語ごとに、本番の版と対照の版（返事の行を抜いた版）を、
それぞれ新しい持ち越しから通す。人の読みの中身は読まない（採点は tools/kotoyui_loop2_score.py）。途中で止まった物語は、エラーとして残し、束の残りを測る。
結果: {版, 元: {物語の数, 行の数, 問いの数, 入力の指紋}, 物語: {名前: {本番: {問い: [{日, 番, 種類, 場所, 報告, 聞き返し}], 経験: [{日, 物, 当たり, 外れ}]}, 対照: {…}}}}。
入力の指紋 = 物語.txt を名前の順につないだ物の sha256（人の読みは入れない）。
乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import kotoyui_story as S  # noqa: E402


def run_story(core, story, control):
    """1 つの物語を、新しい持ち越しから通す。→ ({問い, 経験}, 詳しい記録)。"""
    mind, qs, detail = core.new(), [], []
    for d, steps in enumerate(S.to_days(story, control=control), 1):
        mind, replies = core.day(mind, steps)
        for n, r in enumerate(replies, 1):
            row = r["記録"]
            qs.append(dict(日=d, 番=n, 種類=r["種類"], 場所=row["場所"], 報告=row["報告"], 聞き返し=r["聞き返し"]))
            detail.append(dict(日=d, 番=n, 返事=r["返事"], 記録=row))
    exp = {}
    for e in mind["経験"]:
        key = (e["出典"]["日"], e["出典"]["物"])
        exp.setdefault(key, dict(日=key[0], 物=key[1], 当たり=[], 外れ=[]))
        exp[key]["当たり" if e["結果"] == "支持" else "外れ"].append(e["出どころ"])
    return dict(問い=qs, 経験=list(exp.values())), detail


def run_folder(core, folder, everything=False):
    """フォルダの物語を、名前の順に流す。→ (結果, 詳しい記録)。"""
    import kotoyui_loop_core2 as C2
    names = sorted(fn[:-4] for fn in os.listdir(folder) if fn.endswith(".txt") and not fn.startswith("MANIFEST")
                   and (everything or os.path.exists(os.path.join(folder, fn[:-4] + ".gold.json"))))
    h = hashlib.sha256()
    out, det, lines, nq, errors = {}, {}, 0, 0, 0
    for name in names:
        with open(os.path.join(folder, name + ".txt"), "rb") as f:
            raw = f.read()
        h.update(raw)
        out[name], det[name] = {}, {}
        for label, control in (("本番", False), ("対照", True)):
            try:                                                    # 途中で止まっても、束の残りは測る（止まった物語は、答えなしとして採点される）
                story = S.parse_story(raw.decode("utf-8"))
                res, detail = run_story(core, story, control)
                lines += sum(1 for d in S.to_days(story, control=control) for st in d if "行" in st)
            except Exception as e:                                  # noqa: BLE001
                res, detail = dict(問い=[], 経験=[], エラー="%s: %s" % (type(e).__name__, e)), []
                errors += 1
            out[name][label], det[name][label] = res, detail
            nq += len(res["問い"])
    result = dict(版=C2.VERSION, 元=dict(物語の数=len(names), 行の数=lines, 問いの数=nq, エラー=errors, 入力の指紋=h.hexdigest()), 物語=out)
    return result, det


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--out", required=True)
    ap.add_argument("--detail")
    ap.add_argument("--boards", help="読みの板（既定は assets/loop2/boards.json）")
    ap.add_argument("--all", action="store_true", help="人の読み（.gold.json）の無い台本も流す")
    a = ap.parse_args(argv)
    import kotoyui_loop_core2 as C2
    import kotoyui_report_reader as R
    core = C2.Core(reader=R.make(boards=R.load_boards(a.boards))) if a.boards else C2.Core()
    result, det = run_folder(core, a.folder, a.all)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
    if a.detail:
        with open(a.detail, "w", encoding="utf-8", newline="\n") as f:
            json.dump(det, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(json.dumps(result["元"], ensure_ascii=False))


if __name__ == "__main__":
    main()
