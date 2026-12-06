"""試験環境「栞」の選択の段・入出力の契約 v0.1（掲示板 #457）: 窓の文だけから「選択／保留／未接続」を受け取り、記録して採点する試験器。

これは試験器で、ことゆいの本体・重み・しきい値は変えない。人物を選ぶ新しい規則も作らない（#457）。
対象は「誰？」と一人を問う問い。
  入力（後段へ渡す物）: 問いの文と、その時点で窓に入った文の 出典ID と本文だけ。本文の順（章・段落・文）に並べ直し、取得の順位は渡さない。
    検索方式名・順位・点・正解の位置・人物候補の一覧・札・未読の本文は渡さない。D（試験側が渡した文）も同じ形で、印を付けない。
  出力（後段から受け取る物）: 状態 = 選択／保留／未接続。
    選択: 指す表現（人物を指す語。氏名に限らない）と 根拠ID。保留: 得られた根拠ID（空でもよい）。未接続: 呼べる後段が無い。
  後段: 既存の部品で、候補を渡さずにこの契約で返せる物は無い（日誌照合・問いの波・attach2・読み直し ③ はどれも候補を要る）。
    既定は「未接続」。固定の模擬出力を渡して記録と採点を確かめられるが、模擬はことゆいの回答に数えない。
採点（札は採点だけが読む。別欄で数え、合算しない）:
  人物の意味: 指す表現が、札の答えか、採点側が認める表現（問いの時点で一人に定まる役割・言い換え）と一致するか。
  根拠: 札の組（acceptable_sets）のどれかが、根拠IDに全部含まれるか（人物・動作・時点を支える文の組は札の作り手が決める）。
  窓の外の根拠ID: 渡していない文を根拠に挙げた数（別欄。分類は変えない）。
  分類: 根拠つき正答／根拠なしの正答（偶然の正答名）／別人／根拠の無い問いで選択／
        保留（既読全文でも決まらない・妥当）／保留（この窓では妥当・全文基準では未回答）／保留（根拠は窓に在った）／未接続。
乱数なし。
"""
from __future__ import annotations

import json
import re

VERSION = "栞・選択の契約 v0.1"
STATES = ("選択", "保留", "未接続")
KINDS = ("根拠つき正答", "根拠なしの正答", "別人", "根拠の無い問いで選択",
         "保留（既読全文でも決まらない）", "保留（この窓では妥当・全文基準では未回答）", "保留（根拠は窓に在った）", "未接続")
SOURCE = ("実出力", "模擬")
# 既存の部品で、候補を渡さずに契約の各欄を実際に埋められるか（#457 の問い）。
EXISTING = {
    "入力（問いと窓の文）": "実際に作れる（窓口 v0.3 の出力から）",
    "状態": "未接続だけ実際に返せる。選択と保留は模擬だけ",
    "指す表現": "模擬だけ（候補なしで人物を返す既存の部品が無い）",
    "根拠ID": "模擬だけ",
    "保留の得られた根拠ID": "模擬だけ",
    "採点": "実際にできる（札は採点だけが読む）",
}


def _order(pid):
    """出典ID の末尾 章.段落.文 を数の組に（本文の順を復元する）。"""
    return tuple(int(x) for x in pid.split(".")[-3:])


def make_input(row, question, method, cond):
    """窓口の出力 1 行から、後段への入力を作る。→ dict(問い, 文=[dict(出典ID, 本文)])。方式名・順位・点・条件名は入れない。"""
    ids = row["窓"][method][cond]["窓"]
    sents = [dict(出典ID=p, 本文=row["出典"][p]) for p in sorted(set(ids), key=_order)]
    return dict(問い=question, 文=sents)


def not_connected(_inp):
    """既定の後段: 呼べる後段が無い。"""
    return dict(状態="未接続")


def check_output(out):
    """後段の出力の形を確かめる。形が違えば止まる。"""
    s = out.get("状態")
    assert s in STATES, f"状態が契約に無い: {s}"
    if s == "選択":
        assert isinstance(out.get("指す表現"), str) and out["指す表現"].strip(), "選択には指す表現が要る"
        assert isinstance(out.get("根拠ID"), list), "選択には根拠ID の並びが要る（空でもよい）"
    if s == "保留":
        assert isinstance(out.get("根拠ID", []), list), "保留の根拠ID は並び"
    return out


def run_select(rows, questions, backend=None, mock=None):
    """窓口の出力行ごと・方式ごと・条件ごとに入力を作り、後段に渡して出力を記録する。
    questions = {問いID: 問いの文}（問い.json から）。mock = {(問いID, 方式, 条件) を "問いID|方式|条件" にした鍵: 出力} が有れば、その鍵は模擬の出力を使い、出所を「模擬」にする。"""
    backend = backend or not_connected
    out = []
    for r in rows:
        for m, conds in r["窓"].items():
            for c in conds:
                inp = make_input(r, questions[r["問いID"]], m, c)
                key = f"{r['問いID']}|{m}|{c}"
                if mock is not None and key in mock:
                    o, src = check_output(dict(mock[key])), SOURCE[1]
                else:
                    o, src = check_output(backend(inp)), SOURCE[0]
                out.append(dict(版=VERSION, 作品ID=r["作品ID"], 問いID=r["問いID"], 方式=m, 条件=c, 読了位置=r["読了位置"],
                                入力=inp, 出力=o, 出所=src))
    return out


def _norm(s):
    return re.sub(r"\s+", "", s or "")


def _short(pid, work_id):
    """札と出典ID の書き方の違い（作品ID の有無）をそろえる。"""
    return pid[len(work_id) + 1:] if pid.startswith(work_id + ".") else pid


def classify(rec, key, accepted=()):
    """1 行を採点する。key = 札の 1 問（answer, acceptable_sets）。accepted = 採点側が認める表現の追加。→ dict（別欄）。"""
    w = rec["作品ID"]
    sets = [set(_short(p, w) for p in s) for s in (key.get("acceptable_sets") or [])]
    names = {_norm(key.get("answer"))} | {_norm(a) for a in accepted} if key.get("answer") else set()
    names.discard("")
    window = {_short(s["出典ID"], w) for s in rec["入力"]["文"]}
    o = rec["出力"]
    ev = {_short(p, w) for p in o.get("根拠ID", [])}
    meaning = support = None
    if o["状態"] == "未接続":
        kind = KINDS[7]
    elif o["状態"] == "選択":
        meaning = _norm(o["指す表現"]) in names
        support = any(s <= ev for s in sets)
        if not sets:
            kind = KINDS[3]
        elif meaning and support:
            kind = KINDS[0]
        elif meaning:
            kind = KINDS[1]
        else:
            kind = KINDS[2]
    else:
        if not sets:
            kind = KINDS[4]
        elif any(s <= window for s in sets):
            kind = KINDS[6]
        else:
            kind = KINDS[5]
    return dict(問いID=rec["問いID"], 方式=rec["方式"], 条件=rec["条件"], 出所=rec["出所"], 状態=o["状態"], 分類=kind,
                人物の意味=meaning, 根拠が支える=support, 窓に札の組が在る=any(s <= window for s in sets) if sets else None,
                窓の外の根拠ID=len(ev - window))


def score_select(recs, keys, accepted=None):
    """keys = 札（{問いID: {answer, acceptable_sets, …}}）。accepted = {問いID: [認める表現]}（採点側、任意）。
    実出力と模擬を分けて、分類ごとに数える。模擬はことゆいの回答に数えない。"""
    accepted = accepted or {}
    rows = [classify(r, keys[r["問いID"]], accepted.get(r["問いID"], ())) for r in recs]
    tot = {s: {} for s in SOURCE}
    for x in rows:
        t = tot[x["出所"]].setdefault(x["条件"], {k: 0 for k in KINDS})
        t[x["分類"]] += 1
    return dict(版=VERSION, 集計=tot, 行=rows, 注="模擬の行はことゆいの回答に数えない。D は参考で、比べる対象に入れない。")
