"""文から出来事の日を取り出す入口が、今の解析でどこまで取れるか（研究担当 #1038、測る側の claude、開発用の読み出し）。

  python tools/kotoyui_day_entry_run.py --out 出力.json [--words 語.json]

答えを良くする規則は足さない。今ある部品をそのまま通して、何が取れたかを残すだけ:
  行ごと   出来事の控え（i49zzzzz_event_note.note）: 述語の原形と、その述語に付いた名詞の句・係り方・助詞。
           解析の口（kotoyui_parser、中身は GiNZA）の語の並びから、文の根の語と、根に付いた助動詞などの表の形。
  問いごと 問いの入口 v0.9（i49zzzzz_situation_front の hear / ask）: 問いの物、物の場所（状態・場所・出典の行）、回答、保留の理由。
観測の欄（採点側。核へは渡さない）: 「日目」を含む句がどこへ行ったか（行では どの述語の どの係り方か、
  問いでは 問いの物 か 場所 か どこにも無いか）。報告の日（「N日目の報告です」の行）と出来事の日の句が、別の行に分かれたか。
  予定の行で、根が「予定」の側か「移す」の側か。
例（研究担当の文。物A・入れ物A・鞄 は --words で実際の語に替える）:
  一 「1日目に物Aを入れ物Aに入れました。」「6日目に物Aを鞄へ移しました。」
  二 一の 2 行を逆の順に
  三 「6日目の報告です。」「1日目に物Aを入れ物Aに入れていました。」「12日目の報告です。」「6日目に物Aを鞄へ移しました。」
  四 一の 2 行目を「6日目に物Aを鞄へ移す予定です。」に
問い（例ごとに別々に、会話を作り直して問う）: 「4日目には物Aはどこにありましたか？」「6日目に移した直後、物Aはどこにありましたか？」
v0.2（研究担当 #1041）: --set 言い方 で、言い方を替えた 5 例と 2 問を読む（--set 日目 は v0.1 と同じ）。
  先の行「1日目に物Aを入れ物Aに入れました。」の後に、①「4日目に物Aを鞄へ移しました。」②「そこから三日後に物Aを鞄へ移しました。」
  ③「その翌日、物Aを鞄へ移しました。」④「5日目の報告です。昨日、物Aを鞄へ移しました。」（1 行に 2 文のまま）。
  対照 ⑤「昨日、物Aを鞄へ移しました。」を先の行なしで単独に（発話の日は無い）。
  問い「物Aは昨日どこにありましたか？」「物Aを移した翌日、どこにありましたか？」。
  行ごとに、解析の語の並び（表の形・品詞・掛かる先の語・掛かり方）を全部残す（文の根は全部）。観測の目印を MARKS に広げる。
手で置いた値: 観測の目印「日目」、v0.2 で MARKS（採点側だけで使う）。例と問いの文は研究担当の物。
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

VERSION = "出来事の日の入口の読み出し v0.2"
MARK = "日目"
MARKS = ("日目", "日後", "翌日", "昨日", "そこから")

EXAMPLES = {
    "一": ["1日目に{物}を{入}に入れました。", "6日目に{物}を{鞄}へ移しました。"],
    "三": ["6日目の報告です。", "1日目に{物}を{入}に入れていました。", "12日目の報告です。", "6日目に{物}を{鞄}へ移しました。"],
    "四": ["1日目に{物}を{入}に入れました。", "6日目に{物}を{鞄}へ移す予定です。"],
}
EXAMPLES["二"] = EXAMPLES["一"][::-1]
ORDER = ("一", "二", "三", "四")
QUESTIONS = ["4日目には{物}はどこにありましたか？", "6日目に移した直後、{物}はどこにありましたか？"]
FIRST = "1日目に{物}を{入}に入れました。"
SETS = {
    "日目": (EXAMPLES, ORDER, QUESTIONS),
    "言い方": ({"①": [FIRST, "4日目に{物}を{鞄}へ移しました。"],
              "②": [FIRST, "そこから三日後に{物}を{鞄}へ移しました。"],
              "③": [FIRST, "その翌日、{物}を{鞄}へ移しました。"],
              "④": [FIRST, "5日目の報告です。昨日、{物}を{鞄}へ移しました。"],
              "⑤": ["昨日、{物}を{鞄}へ移しました。"]},
             ("①", "②", "③", "④", "⑤"),
             ["{物}は昨日どこにありましたか？", "{物}を移した翌日、どこにありましたか？"]),
}


def has_mark(w):
    return any(k in w for k in MARKS)


def fill(s, names):
    return s.format(物=names["物"], 入=names["入れ物A"], 鞄=names["鞄"])


def line_view(no, text, parse, N):
    toks = parse(text)
    root = [t for t in toks if t[3] == 0]
    r = root[-1] if root else None
    by = {t[0]: t for t in toks}
    deps = [dict(語=t[5], 品詞=t[2], 掛かり方=t[4]) for t in toks if r and t[3] == r[0] and t[4] in ("aux", "cop", "mark")]
    note = N.note(no, text, parse)
    days = [dict(述語=p["原形"], 句=n["句"], 係り方=n["係り方"], 助詞=n["助詞"]) for p in note["述語"] for n in p["名詞"] if has_mark(n["句"])]
    return dict(行=no, 根=dict(原形=r[1], 品詞=r[2], 表の形=r[5]) if r else None, 根に付く語=deps,
                根の全部=[dict(原形=t[1], 品詞=t[2], 表の形=t[5]) for t in root],
                語の並び=[[t[5], t[2], by[t[3]][5] if t[3] in by else "（根）", t[4]] for t in toks],
                述語=[dict(原形=p["原形"], 名詞=[dict(句=n["句"], 係り方=n["係り方"], 助詞=n["助詞"]) for n in p["名詞"]]) for p in note["述語"]],
                日の句=days, 日の句が述語に付かない=has_mark(text) and not days)


def ask_view(lines, q, parse, F):
    t = F.open_talk(version=F.VERSION9)
    for ln in lines:
        t = F.hear(t, ln, parse)
    a = F.ask(t, q, parse)
    loc = a.get("物の場所") or {}
    places = loc.get("場所") or []
    out = dict(問い=q, 回答=a["回答"], 保留の理由=a["保留の理由"], 問いの物=loc.get("問いの物"), 状態=loc.get("状態"), 場所=places,
               出典=[dict(行=s["ID"], 述語=s["原形"], 場所=[x["句"] for x in s["場所"]]) for s in loc.get("出典") or []],
               履歴=[dict(行=s["ID"], 述語=s["原形"], 場所=[x["句"] for x in s["場所"]]) for s in loc.get("履歴") or []],
               物が付かない行=loc.get("物が付かない行"))
    qd = [w for w in out["問いの物"] or [] if has_mark(w)]
    pd = [w for w in places if has_mark(w)]
    hd = sorted({x for s in out["履歴"] for x in s["場所"] if has_mark(x)})
    out["観測"] = dict(問いの日の行き先="問いの物" if qd else "どこにも無い", 問いの物の中の日=qd, 場所の中の日=pd, 履歴の場所の中の日=hd)
    return out


def run(names, which="日目"):
    import i49zzzzz_event_note as N
    import i49zzzzz_situation_front as F
    import kotoyui_parser as KP
    parse = KP.make()
    exs, order, qs = SETS[which]
    res = dict(版=VERSION, 組=which, 入口=F.VERSION9, 控え=N.VERSION, 解析=KP.VERSION, 例={})
    for k in order:
        lines = [fill(s, names) for s in exs[k]]
        res["例"][k] = dict(行=[line_view(i, s, parse, N) for i, s in enumerate(lines, 1)],
                           問い=[ask_view(lines, fill(q, names), parse, F) for q in qs])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 入れ物A, 鞄} の実際の語（無ければ記号のまま）")
    ap.add_argument("--set", default="日目", choices=sorted(SETS))
    a = ap.parse_args()
    names = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄")
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            names.update(json.load(f))
    res = run(names, a.set)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    lab = {names["物"]: "物A", names["入れ物A"]: "入れ物A", names["鞄"]: "鞄"}

    def m(x):
        s = json.dumps(x, ensure_ascii=False)
        for real, sym in sorted(lab.items(), key=lambda kv: -len(kv[0])):
            s = s.replace(real, sym)
        return s
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, sha)).encode("utf-8"))
    for k, e in res["例"].items():
        for v in e["行"]:
            o.write(m(dict(例=k, 行=v["行"], 根=[x["原形"] + "/" + x["品詞"] for x in v["根の全部"]], 根に付く語=[x["語"] for x in v["根に付く語"]], 日の句=v["日の句"], 付かない=v["日の句が述語に付かない"])).encode("utf-8") + b"\n")
            if a.set != "日目":
                o.write(m(dict(例=k, 行=v["行"], 語の並び=["%s/%s→%s/%s" % tuple(t) for t in v["語の並び"]])).encode("utf-8") + b"\n")
        for q in e["問い"]:
            o.write(m(dict(例=k, 問い=q["問い"][:6], 回答=q["回答"], 保留=q["保留の理由"], 問いの物=q["問いの物"], 場所=q["場所"], 出典=q["出典"], 観測=q["観測"])).encode("utf-8") + b"\n")


if __name__ == "__main__":
    main()
