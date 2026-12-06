"""試験環境「栞」の会話段の実行口。作りは `intervention/i49zzzzz_shiori.py` の頭に書いた。

走らせる（途中から再開できる。済んだ ID は飛ばす）:
  python tools/i49zzzzz_shiori_run.py run --input <資料.json …> --results <結果.jsonl> [--info <実行情報.jsonl>] [--no-ginza] [--limit 本数]
採点する（正解札を読むのはここだけ。出るのは数だけ）:
  python tools/i49zzzzz_shiori_run.py score --input <資料.json> --results <結果.jsonl> --keys <札.json> [--out <数.json>] [--split] [--groups <群.json>]
二つの結果を比べる（通し実行と再開した実行、PC と Linux）:
  python tools/i49zzzzz_shiori_run.py same --results <結果A.jsonl> <結果B.jsonl>
資料.json = 会話 1 本、または会話の並び（ファイルは幾つでも渡せる）。同じ ID で資料か計測器の版が違う結果が出力先に有れば止まる（出力先を分ける）。
会話 = [{"ID", "用件": [{"名", "問い", "日誌"}], "記録": [{"名", "文"}], "発話": [{"番号", "話者", "文", "返答": [{"番号", "文"}]}]}]。
札.json = {会話 ID: {番号: {"用件": 名 か "保留", "宛先": 名 か "保留"}}}（返答の番号には 宛先 だけ）。
結果.jsonl は会話 1 本 1 行で、時刻などの実行情報は入れない（別の --info に出す）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "intervention"))
import i49zzzzz_shiori as S  # noqa: E402


def load_items(paths):
    items = []
    for path in ([paths] if isinstance(paths, str) else paths):
        with open(path, encoding="utf-8") as f:
            x = json.load(f)
        items += x if isinstance(x, list) else [x]
    ids = [x["ID"] for x in items]
    assert len(ids) == len(set(ids)), "会話の ID が重なっている"
    return items


def load_results(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def make_parse():
    import spacy
    nlp = spacy.load("ja_ginza")

    def toks(span):
        out = []
        for i, t in enumerate(span, 1):
            head = 0 if t.head.i == t.i else t.head.i - span[0].i + 1
            out.append((i, t.lemma_, t.pos_, head, t.dep_, t.text))
        return out

    def parse(text, sents=False):
        doc = nlp(text)
        return [toks(s) for s in doc.sents] if sents else toks(doc)
    return parse


def peak_mb():
    try:
        import resource
        return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except ImportError:
        return None


def cmd_run(a):
    items = load_items(a.input)
    old = load_results(a.results)
    done = {x["ID"] for x in items if S.is_done(x, old)}
    parse = None if a.no_ginza else make_parse()
    n = 0
    for item in items:
        if item["ID"] in done:
            continue
        if a.limit is not None and n >= a.limit:
            break
        t0 = time.time()
        res = S.run_item(item, parse)
        with open(a.results, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
        if a.info:
            with open(a.info, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(dict(ID=item["ID"], 秒=round(time.time() - t0, 3), 最大メモリMB=peak_mb()), ensure_ascii=False) + "\n")
        n += 1
    print(json.dumps(dict(版=S.VERSION, 資料の会話=len(items), 済んでいた=len(done), 今回走らせた=n, 残り=len(items) - len(done) - n), ensure_ascii=False))


def cmd_score(a):
    items = {x["ID"]: x for x in load_items(a.input)}
    with open(a.keys, encoding="utf-8") as f:
        keys = json.load(f)
    if a.split or a.groups:
        groups = None
        if a.groups:
            with open(a.groups, encoding="utf-8") as f:
                groups = json.load(f)
        out = S.score_split(load_results(a.results), keys, items, groups)
    else:
        out = S.score(load_results(a.results), keys, items)
    out["版"] = S.VERSION
    s = json.dumps(out, ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print(s)


def cmd_replyref(a):
    items = load_items(a.input)
    parse = None if a.no_ginza else make_parse()
    with open(a.results, "w", encoding="utf-8", newline="\n") as f:
        for item in items:
            f.write(json.dumps(S.reply_reference(item, parse), ensure_ascii=False) + "\n")
    print(json.dumps(dict(版=S.REPLY_REF_VERSION, 資料の会話=len(items)), ensure_ascii=False))


def cmd_replyscore(a):
    items = {x["ID"]: x for x in load_items(a.input)}
    with open(a.keys, encoding="utf-8") as f:
        keys = json.load(f)
    s = json.dumps(S.score_reply_reference(load_results(a.results), keys, items), ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print(s)


def cmd_same(a):
    x, dx = S.dedup(load_results(a.results[0]))
    y, dy = S.dedup(load_results(a.results[1]))
    bx, by = {r["ID"]: r for r in x}, {r["ID"]: r for r in y}
    diff = sorted(i for i in set(bx) & set(by) if bx[i] != by[i])
    print(json.dumps(dict(A=len(bx), B=len(by), 片方だけ=len(set(bx) ^ set(by)), 中身の違う会話=len(diff), 違う会話のID=diff[:20], 重なり=[dx, dy]), ensure_ascii=False))
    sys.exit(0 if not diff and set(bx) == set(by) else 1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--input", nargs="+", required=True)
    r.add_argument("--results", required=True)
    r.add_argument("--info")
    r.add_argument("--no-ginza", action="store_true")
    r.add_argument("--limit", type=int)
    r.set_defaults(fn=cmd_run)
    s = sub.add_parser("score")
    s.add_argument("--input", nargs="+", required=True)
    s.add_argument("--results", required=True)
    s.add_argument("--keys", required=True)
    s.add_argument("--out")
    s.add_argument("--split", action="store_true", help="全体と機械の末尾の群に分けて出す（採点 v0.3）")
    s.add_argument("--groups", help="会話 ID → 人の付けた群の名 の JSON（--split を含む）")
    s.set_defaults(fn=cmd_score)
    p = sub.add_parser("replyref", help="返答を直接与える参考条件（#434）。結果は上書き")
    p.add_argument("--input", nargs="+", required=True)
    p.add_argument("--results", required=True)
    p.add_argument("--no-ginza", action="store_true")
    p.set_defaults(fn=cmd_replyref)
    q = sub.add_parser("replyscore")
    q.add_argument("--input", nargs="+", required=True)
    q.add_argument("--results", required=True)
    q.add_argument("--keys", required=True)
    q.add_argument("--out")
    q.set_defaults(fn=cmd_replyscore)
    c = sub.add_parser("same")
    c.add_argument("--results", nargs=2, required=True)
    c.set_defaults(fn=cmd_same)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
