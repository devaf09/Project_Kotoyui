"""栞・役割の数 v0.1（掲示板 #467）の実行。

  学び:   python tools/i49zzzzz_shiori_roles_run.py learn --pairs <対.json> --out <数.json>      （空の状態から）
  照合:   python tools/i49zzzzz_shiori_roles_run.py check --pairs <対.json> --state <数.json>   （別プロセスで読み直し、数え直しと一致するか）
  問いから: python tools/i49zzzzz_shiori_roles_run.py ask --state <数.json> --questions <問い.json> --sentences <文.json> --out <出力.json>
  読み出し: python tools/i49zzzzz_shiori_roles_run.py read --state <数.json> --sentences <文.json> --target 受け取る,nsubj,が --out <出力.json>
対.json は [{"ID", "前", "後"}]、文.json は [{"ID", "文"}]。解析器は GiNZA（make_parse と同じ形）。出力は LF。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
sys.path.insert(0, HERE)

import i49zzzzz_shiori_roles as R  # noqa: E402


def _parse():
    from i49zzzzz_shiori_run import make_parse
    return make_parse()


def _json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _write(p, s):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def cmd_learn(a):
    st = R.new_state()
    rows = R.learn(st, _json(a.pairs), _parse())
    _write(a.out, R.dump(st))
    print(json.dumps(dict(版=R.VERSION, 対ごと=rows, 指紋=R.fingerprint(st), 対応=st["対応"]), ensure_ascii=False))


def cmd_check(a):
    with open(a.state, encoding="utf-8") as f:
        saved = R.load(f.read())
    st = R.new_state()
    R.learn(st, _json(a.pairs), _parse())
    ok = st == saved
    print(json.dumps(dict(一致=ok, 保存の指紋=R.fingerprint(saved), 数え直しの指紋=R.fingerprint(st)), ensure_ascii=False))
    sys.exit(0 if ok else 1)


def cmd_read(a):
    with open(a.state, encoding="utf-8") as f:
        st = R.load(f.read())
    target = a.target.split(",")
    parse = _parse()
    out = [dict(ID=s["ID"], **R.read(st, s["文"], target, parse)) for s in _json(a.sentences)]
    s = json.dumps(dict(版=R.VERSION, 対象の役割=target, 経験の対=st["経験の対"], 指紋=R.fingerprint(st), 読み出し=out), ensure_ascii=False, indent=1)
    _write(a.out, s)
    print(s)


def cmd_ask(a):
    with open(a.state, encoding="utf-8") as f:
        st = R.load(f.read())
    parse = _parse()
    sents = _json(a.sentences)
    out = [dict(ID=q["ID"], **R.ask(st, q["問い"], sents, parse)) for q in _json(a.questions)]
    s = json.dumps(dict(版=R.ASK_VERSION, 経験の対=st["経験の対"], 指紋=R.fingerprint(st), 問い=out), ensure_ascii=False, indent=1)
    _write(a.out, s)
    print(s)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("learn")
    p.add_argument("--pairs", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_learn)
    p = sub.add_parser("check")
    p.add_argument("--pairs", required=True)
    p.add_argument("--state", required=True)
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("read")
    p.add_argument("--state", required=True)
    p.add_argument("--sentences", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_read)
    p = sub.add_parser("ask", help="試験側の仮配線: 問いの「誰」が動詞に直接掛かる時だけ、その三つ組を読み出し口へ渡す")
    p.add_argument("--state", required=True)
    p.add_argument("--questions", required=True)
    p.add_argument("--sentences", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_ask)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
