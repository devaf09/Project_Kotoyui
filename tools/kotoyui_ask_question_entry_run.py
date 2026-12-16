"""問いの入口の診断: 既存の問いの読みが、どの段で 対象・時点・求める情報 を失うか（研究担当 #1302、測る側の claude、1 回）。

  python tools/kotoyui_ask_question_entry_run.py --out 出力.json

本体は変えない。新しい文型も部品も足さない。場面は 510 節の日を足した組（13日の封筒の記録）を共通に使う。
問いは、前に通った形（487 節の X3 の入れ物の名だけ替えた文）を基準に、1 つずつ替えた列を置く:
  終わり（か → か？ → た？）、語順（何を入れましたか → 入れた物は何ですか）、日の有無、求める情報（物・有無・大小・品名）。
  510 節で読めなかった原文の問い 3 つと「入れた物は何ですか？」も入れる。
問いごとに残す物: 解析の行（測る側が作った問いの文だけ）、根の語、記録の読みの 物・先・日、問いの読みの戻り値を丸ごと（保留 の理由を含む）、
  止まった段、答えと開いた行（有無の問いは根拠の行も数える。510 節の PC の指摘）。
別枠（手渡し）: 問いの値（欄・先・日）を手で渡した時の答えと開いた行。
乱数なし。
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
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402

VERSION = "問いの入口の診断 v0"
A, B, DAY = "封筒", "鞄", 13
SCENE = ["13日の昼に小さい物を一つ、封筒に入れたよ。", "13日に、鞄にも一つ入れたよ。"]
# 名前: (文, 基準から替えた所, 期待の 対象・時点・求める情報)
ASKS = {
    "基準": ("13日に封筒に何を入れましたか", "なし（487 節の X3 の入れ物の名だけ替えた）", (A, DAY, "物")),
    "終わり 1": ("13日に封筒に何を入れましたか？", "終わりに ？ を足す", (A, DAY, "物")),
    "終わり 2": ("13日に封筒に何を入れた？", "終わり 1 の 入れましたか を 入れた に替える", (A, DAY, "物")),
    "基準・鞄": ("13日に鞄に何を入れましたか", "入れ物の名", (B, DAY, "物")),
    "日なし": ("封筒に何を入れましたか", "日を抜く", (A, None, "物")),
    "語順": ("13日に封筒に入れた物は何ですか", "語順（入れた物は何）", (A, DAY, "物")),
    "語順・？": ("13日に封筒に入れた物は何ですか？", "語順 に ？ を足す（510 節の文）", (A, DAY, "物")),
    "語順・日なし・？": ("封筒に入れた物は何ですか？", "語順・？ から日を抜く", (A, None, "物")),
    "有無": ("13日に封筒に何か入れましたか", "何を を 何か に替える", (A, DAY, "有無")),
    "有無・？": ("13日に封筒に何か入れましたか？", "有無 に ？ を足す（510 節の文）", (A, DAY, "有無")),
    "有無・鞄": ("13日に鞄に何か入れましたか", "有無 の入れ物の名", (B, DAY, "有無")),
    "大小": ("13日に封筒に入れた物は大きかったですか", "語順 の 何 を 大きかった に替える", (A, DAY, "大小")),
    "大小・原文": ("封筒に入れた物は大きかった？", "510 節の原文", (A, None, "大小")),
    "品名": ("13日に封筒に入れた物の名前は何ですか", "語順 の 物 を 物の名前 に替える", (A, DAY, "品名")),
    "品名・原文 1": ("封筒に入れた物の名前は？", "510 節の原文（人が補う問い）", (A, None, "品名")),
    "品名・原文 2": ("封筒の中身、品名まで教えてくれる？", "510 節の原文", (A, None, "品名")),
}
# 別枠: 問いの値を手で渡す
HAND = {"物・封筒": dict(欄="物", 値=dict(物=None, 先=A, 日=DAY)), "物・鞄": dict(欄="物", 値=dict(物=None, 先=B, 日=DAY)),
        "物・封筒・日なし": dict(欄="物", 値=dict(物=None, 先=A, 日=None)),
        "有無・封筒": dict(欄="有無", 値=dict(物=None, 先=A, 日=DAY)), "有無・鞄": dict(欄="有無", 値=dict(物=None, 先=B, 日=DAY))}


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def stage(qr):
    """止まった段の名（問いの読み v0 の順）。"""
    if not qr.get("問い"):
        return "1 問いと見ない"
    if qr.get("保留") == "述語が取れない":
        return "2 述語"
    if qr.get("保留") == "問われた位置が取れない":
        return "3 問われた位置"
    return "通った" if qr.get("欄") else "不明"


def reach(L, rows, q):
    """答えと、答えに使った行。有無の問いは根拠の行も返す。"""
    if q["欄"] == "有無":
        ref = X.refer(L, rows, q)
        return dict(答え=dict(有無=ref["答え"], 物=ref["物"]), 根拠=ref["根拠"], 判断=ref["判断"], 開いた=[])
    an = Q.answer(L, rows, q)
    return dict(答え=an["表からの回答"], 根拠=None, 判断=None, 開いた=an["開いた"])


def one(parse, L, rows, text):
    toks = parse(text)
    root = next((t for t in toks if t[3] == 0), None)
    rec = safe(lambda: {k: LE.read(toks).get(k) for k in ("物", "先", "日")})
    qr = safe(lambda: N.read_q(toks, True))
    out = dict(解析=[list(t) for t in toks], 根=None if root is None else [root[1], root[2]], 記録の読み=rec, 問いの読み=qr)
    if "止まった" in qr:
        out["段"] = "例外"
        return out
    out["段"] = stage(qr)
    if qr.get("問い") and qr.get("欄"):
        out["届いた先"] = safe(lambda: reach(L, rows, dict(欄=qr["欄"], 値=qr["値"])))
    return out


def run(parse):
    L, rows = T.build(parse, SCENE, True)
    res = dict(版=VERSION, 問いの読み=Q.VERSION, 場面=dict(行=[[x["行"], x["表"]["結果"], x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows],
                                                  表=[[x["ID"], x["物"], x["入れ物"], x["日"], x["状態"]] for x in L.table()]), 問い={}, 別枠={})
    for name, (text, change, want) in ASKS.items():
        v = one(parse, L, rows, text)
        qr = v["問いの読み"]
        val = qr.get("値") or {}
        v.update(文=text, 替えた所=change, 期待=dict(対象=want[0], 時点=want[1], 求める情報=want[2]),
                 取れた=dict(対象=val.get("先"), 時点=val.get("日"), 求める情報=qr.get("欄")))
        res["問い"][name] = v
    for name, q in HAND.items():
        res["別枠"][name] = dict(渡した値=q, **safe(lambda q=q: reach(L, rows, q)))
    return res


def lines_of(res):
    out = [dict(場面=res["場面"])]
    for name, v in res["問い"].items():
        out.append(dict(問いの名=name, 段=v["段"], 根=v["根"], 取れた=v["取れた"], 届いた先=v.get("届いた先")))
    for name, v in res["別枠"].items():
        out.append(dict(別枠=name, **{k: v.get(k) for k in ("答え", "根拠", "開いた", "止まった")}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
