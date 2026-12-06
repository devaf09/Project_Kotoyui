"""栞・章読み段 v0.1 の実行（掲示板 #437）。

  通し:   python tools/i49zzzzz_shiori_chapter_run.py run --text <本文.txt> --questions <問い.json> --out <通し.jsonl>
  途中まで: python tools/i49zzzzz_shiori_chapter_run.py run --text … --questions … --out <前半.jsonl> --stop-after 1 --state <状態.json>
  再開:   python tools/i49zzzzz_shiori_chapter_run.py resume --text … --questions … --state <状態.json> --out <後半.jsonl>
  照合:   python tools/i49zzzzz_shiori_chapter_run.py same --a <通し.jsonl> --b <前半.jsonl> <後半.jsonl>
  窓口:   python tools/i49zzzzz_shiori_chapter_run.py window --text … --questions … --out <窓.jsonl> --k 2 [--given <必要な文.json>]
  窓の採点: python tools/i49zzzzz_shiori_chapter_run.py windowscore --results <窓.jsonl> --keys <必要な文.json> [--out <数.json>]
  選択の契約: python tools/i49zzzzz_shiori_chapter_run.py select --results <窓.jsonl> --questions <問い.json> --out <選択.jsonl> [--mock <模擬.json>]
  選択の採点: python tools/i49zzzzz_shiori_chapter_run.py selectscore --results <選択.jsonl> --keys <札.json> [--accepted <認める表現.json>] [--out <数.json>]
問い.json は {"work_id": …, "questions": [{"id", "after_chapter", "text"}]}。正解の札は読まない。出力は LF。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))

import i49zzzzz_shiori_chapter as S  # noqa: E402
import i49zzzzz_shiori_select as P  # noqa: E402


def load(a):
    with open(a.text, encoding="utf-8") as f:
        text = f.read()
    with open(a.questions, encoding="utf-8") as f:
        qs = json.load(f)
    return text, qs["work_id"], qs["questions"]


def write_rows(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def write_state(path, state):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(state, f, ensure_ascii=False, sort_keys=True)


def summary(rows, state):
    return dict(版=S.VERSION, 作品ID=state["作品ID"], 本文の指紋=state["本文の指紋"], 読了章=state["読了章"],
                索引の文の数=len(state["索引"]), 既読範囲=S.read_range(state), 出した問い=[r["問いID"] for r in rows],
                状態の指紋=S.state_print(state))


def cmd_run(a):
    text, work, qs = load(a)
    rows, state = S.run(text, work, qs, stop_after=a.stop_after)
    write_rows(a.out, rows)
    if a.state:
        write_state(a.state, state)
    print(json.dumps(summary(rows, state), ensure_ascii=False))


def cmd_resume(a):
    text, work, qs = load(a)
    with open(a.state, encoding="utf-8") as f:
        state = json.load(f)
    rows, state = S.run(text, work, qs, state=state)
    write_rows(a.out, rows)
    print(json.dumps(summary(rows, state), ensure_ascii=False))


def cmd_window(a):
    text, work, qs = load(a)
    given = None
    if a.given:
        with open(a.given, encoding="utf-8") as f:
            given = json.load(f)
    rows = S.run_window(text, work, qs, a.k, given=given)
    write_rows(a.out, rows)
    print(json.dumps(dict(版=S.WINDOW_VERSION, 作品ID=work, 追加の数=a.k, 問い=[r["問いID"] for r in rows], D条件=given is not None), ensure_ascii=False))


def cmd_windowscore(a):
    rows = read_rows([a.results])
    with open(a.keys, encoding="utf-8") as f:
        need = json.load(f)
    s = json.dumps(S.score_window(rows, need), ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print(s)


def read_rows(paths):
    out = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            out += [json.loads(x) for x in f if x.strip()]
    return out


def cmd_same(a):
    x, y = read_rows([a.a]), read_rows(a.b)
    h = lambda r: hashlib.sha256(json.dumps(r, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    diff = [r["問いID"] for r, s in zip(x, y) if r != s]
    ok = len(x) == len(y) and not diff
    print(json.dumps(dict(通し=len(x), 分けた=len(y), 違う問い=diff, 通しの行=[h(r) for r in x], 分けた行=[h(r) for r in y], 一致=ok), ensure_ascii=False))
    sys.exit(0 if ok else 1)


def cmd_select(a):
    rows = read_rows([a.results])
    with open(a.questions, encoding="utf-8") as f:
        qs = {q["id"]: q["text"] for q in json.load(f)["questions"]}
    mock = None
    if a.mock:
        with open(a.mock, encoding="utf-8") as f:
            mock = json.load(f)
    recs = P.run_select(rows, qs, mock=mock)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    n = {}
    for r in recs:
        k = f"{r['出所']}・{r['出力']['状態']}"
        n[k] = n.get(k, 0) + 1
    print(json.dumps(dict(版=P.VERSION, 行=len(recs), 内訳=n), ensure_ascii=False))


def cmd_selectscore(a):
    recs = read_rows([a.results])
    with open(a.keys, encoding="utf-8") as f:
        keys = {k: v for k, v in json.load(f).items() if isinstance(v, dict)}
    acc = None
    if a.accepted:
        with open(a.accepted, encoding="utf-8") as f:
            acc = json.load(f)
    s = json.dumps(P.score_select(recs, keys, acc), ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print(s)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("run", cmd_run), ("resume", cmd_resume)):
        p = sub.add_parser(name)
        p.add_argument("--text", required=True)
        p.add_argument("--questions", required=True)
        p.add_argument("--out", required=True)
        p.add_argument("--state", required=(name == "resume"))
        if name == "run":
            p.add_argument("--stop-after", type=int)
        p.set_defaults(fn=fn)
    w = sub.add_parser("window", help="窓口 v0.3（v0.2 と同じ選び方に生の点の記録）: A 上位3・B 順位順に k 文・C 前後から k 文・D 渡した必要な文（--given、試験側だけ）")
    w.add_argument("--text", required=True)
    w.add_argument("--questions", required=True)
    w.add_argument("--out", required=True)
    w.add_argument("--k", type=int, required=True)
    w.add_argument("--given")
    w.set_defaults(fn=cmd_window)
    ws = sub.add_parser("windowscore")
    ws.add_argument("--results", required=True)
    ws.add_argument("--keys", required=True)
    ws.add_argument("--out")
    ws.set_defaults(fn=cmd_windowscore)
    se = sub.add_parser("select", help="選択の契約 v0.1: 窓の文だけを後段へ渡し、選択／保留／未接続を記録（既定は未接続、--mock は模擬）")
    se.add_argument("--results", required=True)
    se.add_argument("--questions", required=True)
    se.add_argument("--out", required=True)
    se.add_argument("--mock")
    se.set_defaults(fn=cmd_select)
    ss = sub.add_parser("selectscore", help="選択の採点（札は採点だけが読む）")
    ss.add_argument("--results", required=True)
    ss.add_argument("--keys", required=True)
    ss.add_argument("--accepted")
    ss.add_argument("--out")
    ss.set_defaults(fn=cmd_selectscore)
    c = sub.add_parser("same")
    c.add_argument("--a", required=True)
    c.add_argument("--b", nargs="+", required=True)
    c.set_defaults(fn=cmd_same)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
