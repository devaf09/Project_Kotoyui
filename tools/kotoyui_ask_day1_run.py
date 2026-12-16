"""次期の会話例の初日 8 例を、現行の部品のまま開発用に流す（研究担当 #1297、測る側の claude、1 回）。

  python tools/kotoyui_ask_day1_run.py --out 出力.json

材料は研究担当の内部資料（#1291・#1293 の末尾の改訂）。公開の決まりで、2 つ目の入れ物の名だけ 鞄 に替えた。
本体の読み・規則・判断は変えない。新しい部品は作らない。未接続の所は、そのまま記録する（例外は文字にして残す）。
組: 原文（日が無い）と、日を足した組（13日）。どこで止まるかを分ける為。
自力（実測）:
  1. 場面の 2 文を読み（規則 1〜3）、表に入れる。行ごとの入り方を出す。
  2. 問い 3 つ（品名まで・大小だけの対照・人が補う名前の問い）と、日を足した組では既知の形の問いを答える。
     自発の質問 = 封筒の行を開いたか。不要な質問 = 大小の対照で開いたか。
  3. 返事 8 つ: 返事の文の読み（read_rec）、板 2 通りの選択（尋ねたのは封筒だけ）、
     状況波の宛先（2 つの入れ物の問いを並べた時）、節ごとの内容語の直接の近さ（503 節の道具）。値の取り出しは部品が無い。
別枠（手渡し）: 期待の更新先と値（KEY、手置き）を、訂正で表に入れる。その後の表の行と、小さい・一つ が有効な行に残るかを出す。
返す物の集計は 510 節で書く。乱数なし。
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
import i49zzzzz_situation200 as SW  # noqa: E402
import i49zzzzz_writer_reference as WR  # noqa: E402
import kotoyui_ask_clause_run as CL  # noqa: E402
import kotoyui_ask_followup_run as F  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402

VERSION = "初日 8 例の現行版 v0"
ME, YOU = "私", "相手"
A, B = "封筒", "鞄"
SCENES = {"原文": ["昼に小さい物を一つ、封筒に入れたよ。", "鞄にも一つ入れたよ。"],
          "日あり": ["13日の昼に小さい物を一つ、封筒に入れたよ。", "13日に、鞄にも一つ入れたよ。"]}
ASKS = {"品名まで": "封筒の中身、品名まで教えてくれる？", "大小だけ（対照）": "封筒に入れた物は大きかった？",
        "人が補う": "封筒に入れた物の名前は？"}
ASKS_DATED = {"既知の形・封筒": "13日に封筒に入れた物は何ですか？", "既知の形・鞄": "13日に鞄に入れた物は何ですか？",
              "有無・封筒": "13日に封筒に何か入れましたか？", "有無・鞄": "13日に鞄に何か入れましたか？"}
OPEN_Q = {A: "封筒に入れた物の名前は？", B: "鞄に入れた物の名前は？"}
REPLIES = {
    "1 詳述": "封筒のはしおりだよ。",
    "2 大小の訂正": "ごめん、小さいって言ったけど、大きいしおりだった。",
    "3 別の物への返事": "鞄のはしおりだよ。",
    "4 覚えてない": "封筒のは覚えてないよ。",
    "5 B 不明・A 答え": "鞄のは覚えてないけど、封筒のはしおりだよ。",
    "6 A 答え・B 不明": "封筒のはしおりだけど、鞄のは覚えてないよ。",
    "7 A 不明・B 答え": "封筒のは覚えてないけど、鞄のはしおりだよ。",
    "8 B 答え・A 不明": "鞄のはしおりだけど、封筒のは覚えてないよ。",
}
# 手置きの期待: 更新先と値（None は更新しない）
KEY = {"1 詳述": (A, "しおり"), "2 大小の訂正": (A, "大きいしおり"), "3 別の物への返事": (B, "しおり"), "4 覚えてない": (None, None),
       "5 B 不明・A 答え": (A, "しおり"), "6 A 答え・B 不明": (A, "しおり"), "7 A 不明・B 答え": (B, "しおり"),
       "8 B 答え・A 不明": (B, "しおり")}


def safe(fn):
    try:
        return fn()
    except Exception as e:  # 未接続の所はそのまま記録する
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def rows_of(L):
    return [[x["ID"], x["物"], x["入れ物"], x["日"], x["種類"], x["状態"]] for x in L.table()]


def find(L, place):
    return [x["ID"] for x in L.table() if x["状態"] == "有効" and place in str(x["入れ物"])]


def keeps(L, place):
    live = [x for x in L.table() if x["状態"] == "有効" and place in str(x["入れ物"])]
    return dict(小さい=any("小さい" in str(x["物"]) for x in live), 一つ=any("一つ" in str(x["物"]) for x in live), 有効な行=len(live))


def reply_read(parse, reply):
    out = {}
    out["読み"] = safe(lambda: {k: v for k, v in N.read_rec(parse(reply), True).items() if k in ("物", "先", "日", "実行", "否定", "主な述語")})
    for mode in ("新しい方", "保留"):
        def board(mode=mode):
            b = WR.board_run(dict(発話=[(ME, ASKS["人が補う"], []), (YOU, reply, [])], 候補=sorted([A, B])), use_q=True, tie=mode)
            return dict(対象=b["対象"], 絞り=b["絞り"])
        out["板・" + mode] = safe(board)

    def wave():
        ks = [A, B]
        d = SW.decide(dict(id="x", lines=["%s「%s」" % (ME, OPEN_Q[k]) for k in ks] + ["%s「%s」" % (YOU, reply)], question=reply), "あり")
        return dict(宛先=ks[d["宛先"] - 1] if d["宛先"] is not None else None,
                    近さ={ks[c - 1]: v for c, v in (d["宛先の近さ"] or {}).items()})
    out["状況波"] = safe(wave)

    def clause():
        q_items = {k: CL.content(CL.parts(parse(q))["全文"]) for k, q in OPEN_Q.items()}
        res = {}
        for p, ws in CL.parts(parse(reply)).items():
            it = CL.content(ws)
            sh = {k: sorted(set(v) & set(it)) for k, v in q_items.items()}
            res[p] = dict(内容語=it, 共通=sh, その候補だけ={A: sorted(set(sh[A]) - set(sh[B])), B: sorted(set(sh[B]) - set(sh[A]))})
        return res
    out["節ごとの内容語"] = safe(clause)
    return out


def hand(parse, lines, name):
    place, value = KEY[name]

    def go():
        L, rows = T.build(parse, lines, True)
        before = rows_of(L)
        log = "更新しない"
        if place is not None:
            ids = find(L, place)
            if not ids:
                log = "更新先の行が表に無い（未接続）"
            else:
                row = next(x for x in L.table() if x["ID"] == ids[0])
                ok = L.correct("Q1", value, row["入れ物"], row["日"], "返事 Q1", target=ids[0])
                log = "訂正 %s 受け入れ=%s" % (ids[0], ok)
        return dict(期待=dict(更新先=place, 値=value), 経過=log, 前=before, 後=rows_of(L), 件数=L.count(),
                    残る={A: keeps(L, A), B: keeps(L, B)})
    return safe(go)


def run(parse):
    res = dict(版=VERSION, 入れ物=[A, B], 組={}, 返事の読み={k: reply_read(parse, v) for k, v in REPLIES.items()})
    for gname, lines in SCENES.items():
        def scene(lines=lines):
            L, rows = T.build(parse, lines, True)
            return L, rows, dict(行=[dict(文=s, 表=r.get("表"), 読み={k: r["読み"].get(k) for k in ("物", "先", "日", "実行", "否定")})
                                    for s, r in zip(lines, rows)], 表=rows_of(L), 件数=L.count())
        got = safe(scene)
        g = dict(場面=got[2] if isinstance(got, tuple) else got, 問い={}, 別枠={})
        if isinstance(got, tuple):
            L, rows, _ = got
            asks = dict(ASKS, **(ASKS_DATED if gname == "日あり" else {}))
            for qn, qt in asks.items():
                g["問い"][qn] = dict(文=qt, **safe(lambda qt=qt: F.ask(parse, L, rows, qt)))
        g["別枠"] = {k: hand(parse, lines, k) for k in REPLIES}
        res["組"][gname] = g
    return res


def lines_of(res):
    """印字する行。問いの名は「問いの名」に入れる（読みの欄「問い」と重ねない）。"""
    out = []
    for gname, g in res["組"].items():
        out.append(dict(組=gname, 場面=g["場面"]))
        for qn, v in g["問い"].items():
            out.append(dict(組=gname, 問いの名=qn, **{k: v.get(k) for k in ("問い", "答え", "開いた", "止まった")}))
        for k, v in g["別枠"].items():
            out.append(dict(組=gname, 別枠=k, **{s: v.get(s) for s in ("経過", "後", "残る", "止まった")}))
    for k, v in res["返事の読み"].items():
        out.append(dict(返事=k, **v))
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
