"""要る情報が初めて抜けた段を数える物差しを、既出の U・V・W の 24 問で確かめる（研究担当 #1235、481 節の次の（1）、測る側の claude、1 回）。

  python tools/kotoyui_ask_loss_stage_run.py --out 出力.json

採点専用。本体の読み・規則・判断は変えない（記録の読みは 469 節の規則 1・2、組 規則1〜3 は 477 節の規則 3 を両側に、
問いの読みは 465 節の v0、有無の答えは 473 節の参照、ほかの答えは 465 節の表からの回答）。
組: 規則1〜2 は U・V・W、規則1〜3 は W だけ（U・V は未観測）。U8 は確認の問いで v0 の外なので「未対応」。
段: 0 原文（手で固定、測らない）・1 文を読む・2 表に入れる・3 問いを読む・4a 引く・4b 答えを作る。
手で置いた物（この道具の材料）: 行ごとの原文どおりの欄（ROWS）、問いごとの原文どおりの問い・要る行と欄・正しい答え・段 0（ASKS）。
乱数なし。実際の聞き返しの文は作らない。読み直しの仕組みは無い（直った数は未観測）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49_ledger_entry as LE  # noqa: E402
import kotoyui_ask_entry_run as E  # noqa: E402
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402
import kotoyui_ask_question_unseen_run as U  # noqa: E402
import kotoyui_ask_record_rules_run as RR  # noqa: E402
import kotoyui_ask_unseen2_run as V  # noqa: E402
import kotoyui_ask_unseen3_run as W  # noqa: E402

VERSION = "要る情報が初めて抜けた段 v0"
STAGES = ("1 文を読む", "2 表に入れる", "3 問いを読む", "4a 引く", "4b 答えを作る")

# 原文どおりの欄（手で固定）。物 None は原文に物の名が無い。実行 は行為が在った事、否定 は述語の否定。
def _r(物, 先, 日, 実行, 否定=False):
    return dict(物=物, 先=先, 日=日, 実行=実行, 否定=否定)


ROWS = dict(
    U=[_r("本", "鞄", 5, True), _r(None, "籠", 5, True), _r(None, "鉢", 6, False, True), _r("皿", "籠", 6, True), _r(None, "鞄", 6, True)],
    V=[_r(None, "瓶", 7, True), _r(None, "鉢", 7, True), _r(None, "籠", 8, False, True), _r("鉛筆", "鞄", 8, False),
       _r("傘", "瓶", 8, False, True), _r("帽子", "籠", 7, True), _r(None, "鉢の中", 8, True)],
    W=[_r("手帳", "鍋の中", 10, True), _r("切手", "缶の中", 10, True), _r("傘", "鍋の横", 10, True), _r(None, "瓶", 11, True),
       _r("皿", "籠", 11, True), _r(None, "缶の中", 12, True)],
)
EX = ("先", "日", "実行", "否定")          # 有無で行為が在った・予定の行に要る欄
NEG = ("物", "先", "日", "実行", "否定")   # 有無で否定の行に要る欄（物 は否定の範囲を兼ねる）
OBJ = ("物", "先", "日", "実行")           # 物の問い

# (名, 欄, 値, 要る {行: 欄}, 正しい答え, 段 0)。段 0: 在る／物の名が無い／合う行が無い／未対応。
# 正しい答え: 有無は 有り・無し・不明、物・先・日 は値の並び、物の名が無い時は ("開く", [行])。
def _q(name, field, 日=None, 先=None, 物=None, need=None, right=None, src="在る"):
    return (name, field, dict(物=物, 先=先, 日=日), need or {}, right, src)


ASKS = dict(
    U=[_q("U1", "有無", 5, "籠", need={2: EX}, right="有り"),
       _q("U2", "有無", 5, "鉢", right="不明", src="合う行が無い"),
       _q("U3", "有無", 6, "鉢", need={3: NEG}, right="無し"),
       _q("U4", "物", 5, "籠", need={2: OBJ}, right=("開く", [2]), src="物の名が無い"),
       _q("U5", "物", 6, "鞄", need={5: OBJ}, right=("開く", [5]), src="物の名が無い"),
       _q("U6", "先", None, None, "本", need={1: ("物", "先")}, right=["鞄"]),
       _q("U7", "日", None, "籠", "皿", need={4: ("物", "先", "日")}, right=[6]),
       _q("U8", "確認", 6, "籠", "皿", right=None, src="未対応")],
    V=[_q("V1", "有無", 7, "瓶", need={1: EX}, right="有り"),
       _q("V2", "物", 7, "鉢", need={2: OBJ}, right=("開く", [2]), src="物の名が無い"),
       _q("V3", "有無", 8, "籠", need={3: NEG}, right="無し"),
       _q("V4", "有無", 8, "鞄", need={4: EX}, right="不明"),
       _q("V5", "有無", 8, "瓶", need={5: NEG}, right="不明"),
       _q("V6", "物", 8, "鉢の中", need={7: OBJ}, right=("開く", [7]), src="物の名が無い"),
       _q("V7", "有無", 6, "籠", right="不明", src="合う行が無い"),
       _q("V8", "物", 7, "籠", need={6: OBJ}, right=["帽子"])],
    W=[_q("W1", "物", 10, "鍋の中", need={1: OBJ}, right=["手帳"]),
       _q("W2", "物", 10, "缶の中", need={2: OBJ}, right=["切手"]),
       _q("W3", "物", 10, "鍋の横", need={3: OBJ}, right=["傘"]),
       _q("W4", "物", 10, "鍋", need={1: OBJ}, right=["手帳"]),
       _q("W5", "有無", 11, "瓶", need={4: EX}, right="有り"),
       _q("W6", "有無", 11, "鉢", right="不明", src="合う行が無い"),
       _q("W7", "物", 12, "缶の中", need={6: OBJ}, right=("開く", [6]), src="物の名が無い"),
       _q("W8", "物", 11, "籠", need={5: OBJ}, right=["皿"])],
)
TEXTS = dict(U=(U.LEDGER, [x[1] for x in U.QUESTIONS]), V=(V.LEDGER, [x[1] for x in V.QUESTIONS]),
             W=(W.LEDGER, [x[1] for x in W.QUESTIONS]))
ARMS = {"規則1〜2": ("U", "V", "W"), "規則1〜3": ("W",)}
# 481 節の記入例（手で埋めた 10 問）と、482 節で道具より先に手で埋めた 14 問。値は (組, 名) ごとの「初めて抜けた段」。
HAND = {
    ("規則1〜2", "W5"): "なし", ("規則1〜3", "W5"): "なし", ("規則1〜2", "W7"): "1", ("規則1〜3", "W7"): "なし",
    ("規則1〜2", "W4"): "1", ("規則1〜3", "W4"): "4a", ("規則1〜2", "W1"): "1", ("規則1〜3", "W1"): "なし",
    ("規則1〜2", "W6"): "なし", ("規則1〜3", "W6"): "なし", ("規則1〜2", "V3"): "1", ("規則1〜2", "V2"): "なし",
    ("規則1〜2", "U3"): "1", ("規則1〜2", "U4"): "3", ("規則1〜2", "U7"): "3",
}
HAND14 = {
    ("規則1〜2", "U1"): "なし", ("規則1〜2", "U2"): "なし", ("規則1〜2", "U5"): "なし", ("規則1〜2", "U6"): "なし",
    ("規則1〜2", "U8"): "未対応", ("規則1〜2", "V1"): "なし", ("規則1〜2", "V4"): "なし", ("規則1〜2", "V5"): "なし",
    ("規則1〜2", "V6"): "1", ("規則1〜2", "V7"): "なし", ("規則1〜2", "V8"): "なし",
    ("規則1〜2", "W2"): "1", ("規則1〜3", "W2"): "なし", ("規則1〜2", "W3"): "1", ("規則1〜3", "W3"): "なし",
    ("規則1〜2", "W8"): "なし", ("規則1〜3", "W8"): "なし",
}


def _neg(r):
    return bool(r.get("否定"))


def row_loss(read, truth, fields):
    """要る欄のうち、読みが原文と違う欄。"""
    out = []
    for f in fields:
        got = _neg(read) if f == "否定" else (read.get(f) if read.get(f) not in ("",) else None)
        if got != truth[f]:
            out.append(dict(欄=f, 読み=got, 原文=truth[f]))
    return out


def build(parse, lines, r3):
    reads = [N.read_rec(parse(s), True) if r3 else RR.read_rec(parse(s), True, True) for s in lines]
    L, rows = E.build(reads)
    for x, r in zip(rows, reads):
        x["読み"]["否定"] = list(r.get("否定") or [])
    return L, rows


def reached(L, rows, q, field):
    """答えに使った行の番号（表の行は ID、保留の行は開いた行）と、答え。"""
    if field == "有無":
        ref = X.refer(L, rows, q)
        return [int(i.split("-")[-1]) for i in ref["根拠"]], ref["答え"], ref
    an = Q.answer(L, rows, q)
    known = {k: v for k, v in q["値"].items() if v not in (None, "")}
    hit = [int(x["ID"].split("-")[-1]) for x in L.table()
           if x["状態"] == "有効" and all(x[Q.TABLE[k]] == v for k, v in known.items())]
    return hit + an["開いた"], an["表からの回答"], an


def correct(field, ans, right, opened, need_rows):
    if field == "有無":
        side = X.side(ans)
        return side == right and not (need_rows and ans == "不明（記録なし）")
    if isinstance(right, tuple):
        return not isinstance(ans, list) and sorted(opened) == sorted(right[1])
    return isinstance(ans, list) and sorted(map(str, ans)) == sorted(map(str, right))


def score_one(parse, L, rows, truth_rows, ask, text, r3, swap=None):
    name, field, want, need, right, src = ask
    out = dict(名=name, 段0=src, 抜けた段=[], 初めて抜けた段=None, 混入=[], 注記=[])
    if src == "未対応":
        out["初めて抜けた段"] = "未対応"
        return out
    lost = {s: [] for s in STAGES}
    for i, fields in need.items():
        x = rows[i - 1]
        rl = row_loss(x["読み"], truth_rows[i - 1], fields)
        if rl:
            lost["1 文を読む"].append(dict(行=i, 欄=rl))
        t, r = truth_rows[i - 1], x["読み"]
        # 段 2 は、読めた欄から決まり通りに入ったか（原文との違いは段 1 で数える）。
        exp = "記録" if all(r.get(k) not in (None, "") for k in ("物", "先", "日")) and r.get("実行") else "保留"
        got = "記録" if x["表"]["結果"] == "記録" else "保留"
        if got != exp:
            lost["2 表に入れる"].append(dict(行=i, 読みからの期待=exp, 結果=x["表"]["結果"]))
        others = [f for f in ("物", "先", "日") if f not in fields]
        ol = row_loss(x["読み"], t, others)
        if ol:
            out["注記"].append(dict(要らない欄の崩れ=dict(行=i, 欄=ol)))
    qt = parse(text)
    qr = N.read_q(qt, r3)
    q = dict(欄=qr["欄"], 値=qr["値"]) if qr["問い"] and qr["欄"] else None
    if q is None or q["欄"] != field or q["値"] != want:
        lost["3 問いを読む"].append(dict(成立=bool(qr["問い"]), 欄=qr["欄"], 値=qr["値"], 原文の欄=field, 原文の値=want))
    if q is None:
        ans, hit, opened = None, [], []
    else:
        hit, ans, raw = reached(L, rows, q, q["欄"])
        if swap is not None:  # 模擬だけ: 最後の答えを入れ替える
            ans = swap
        opened = raw.get("開いた", []) if q["欄"] != "有無" else []
    need_rows = sorted(need)
    miss = [i for i in need_rows if i not in hit]
    extra = [i for i in hit if i not in need]
    if q is not None and (miss or extra):
        why = []
        for i in miss:
            r = rows[i - 1]["読み"]
            diff = {k: (q["値"].get(k), r.get(k)) for k in ("先", "日") if q["値"].get(k) not in (None, "") and q["値"].get(k) != r.get(k)}
            why.append(dict(行=i, 問いと行で違う値=diff or "見えない（推定）"))
        lost["4a 引く"].append(dict(届かない行=miss, 要らない行=extra, 根拠=why))
    for i in extra:
        t, r = truth_rows[i - 1], rows[i - 1]["読み"]
        bad = row_loss(r, t, ("物", "先", "日"))
        st = "1 文を読む" if bad else ("3 問いを読む" if lost["3 問いを読む"] else "4a 引く")
        out["混入"].append(dict(行=i, 段=st, 欄=bad))
    ok = q is not None and correct(field, ans, right, opened, need_rows)
    if not ok:
        lost["4b 答えを作る"].append(dict(答え=ans, 正しい答え=right))
    out["答え"] = ans
    out["届いた行"] = hit
    out["抜けた段"] = [s for s in STAGES if lost[s]]
    out["詳しく"] = {s: v for s, v in lost.items() if v}
    first = out["抜けた段"][0].split(" ")[0] if out["抜けた段"] else "なし"
    out["初めて抜けた段"] = first
    out["答えが正しい"] = ok
    out["答えに響かず"] = bool(out["抜けた段"]) and ok and not miss and not extra
    if field == "有無" and need and q is not None and hit:
        out["注記"].append(dict(保留の行を開いた=[i for i in hit if rows[i - 1]["表"]["結果"] != "記録"], 聞き返しに数えない=True))
    if field == "物" and src == "在る" and opened:
        out["要らない聞き返しの候補"] = opened
    return out


def run(parse):
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 部品=[LE.VERSION], 段=list(STAGES), 組={}, 照合={}, 未観測=[
        "U・V の 規則1〜3", "実際に読み直して直った数（読み直しの仕組みが無い）", "要らない実発話の数（聞き返しの文を作らない）"])
    for arm, sets in ARMS.items():
        r3 = arm == "規則1〜3"
        one = {}
        for key in sets:
            lines, qtexts = TEXTS[key]
            L, rows = build(parse, lines, r3)
            for ask, text in zip(ASKS[key], qtexts):
                one[ask[0]] = score_one(parse, L, rows, ROWS[key], ask, text, r3)
        n = [v for v in one.values() if v["段0"] != "未対応"]
        sys_n = [v for v in n if v["段0"] != "物の名が無い"]
        cnt = {s.split(" ")[0]: sum(1 for v in n if v["初めて抜けた段"] == s.split(" ")[0]) for s in STAGES}
        tot = dict(問い=len(one), 未対応=len(one) - len(n), 分母=len(n), 初めて抜けた段=cnt,
                   なし=sum(1 for v in n if v["初めて抜けた段"] == "なし"),
                   答えに響かず=sum(1 for v in n if v.get("答えに響かず")),
                   混入=sum(1 for v in n if v["混入"]),
                   段0_物の名が無い=len(n) - len(sys_n),
                   原文で足りるのに答えられない=sum(1 for v in sys_n if not v.get("答えが正しい")),
                   原文で足りる分母=len(sys_n),
                   要らない聞き返しの候補=sum(1 for v in n if v.get("要らない聞き返しの候補")))
        res["組"][arm] = dict(問い=one, 合計=tot)
    for label, hand in (("記入例10問", HAND), ("先に埋めた14問", HAND14)):
        rows = []
        for (arm, name), want in hand.items():
            got = res["組"][arm]["問い"][name]["初めて抜けた段"]
            rows.append(dict(組=arm, 名=name, 手=want, 道具=got, 一致=got == want))
        res["照合"][label] = dict(件数=len(rows), 一致=sum(r["一致"] for r in rows), 違った=[r for r in rows if not r["一致"]])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    w = lambda x: o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))  # noqa: E731
    o.write(("%s / %s / %s / 出力 sha256 %s\n" % (VERSION, Q.VERSION, LE.VERSION,
                                               hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for arm, v in res["組"].items():
        for name, y in v["問い"].items():
            w(dict(組=arm, 名=name, **{k: y.get(k) for k in ("段0", "初めて抜けた段", "抜けた段", "混入", "答え", "届いた行", "答えに響かず", "注記")}))
        w(dict(組=arm, 合計=v["合計"]))
    w(dict(照合=res["照合"]))
    w(dict(未観測=res["未観測"]))


if __name__ == "__main__":
    main()
