"""求める情報の読み（b）と、品名の不足（c）を、同じ問いで分けて比べる（研究担当 #1308、測る側の claude、1 回）。

  python tools/kotoyui_ask_request_compare_run.py --out 出力.json

本体は変えない。専用の辞書も文型も足さない。
材料: 記録 2 つ（別々に初期化）と、同じ書き出し「13日に封筒に」の問い 5 つ・報告 1 つ・言い換え 2 つ。
(b) 符号化の前の表現を 3 通り作り、どの文が同じ表現に成るかを見る:
   根だけ / 根と、直に掛かる語（見出し語・掛かり方・その助詞）と既存の疑問判定 / そこから助動詞・繋ぎ・記号・文末の助詞を除いた物（自主）。
   人が置いた要求の種類（有無・物・大小・品名・報告）と比べ、同じ種類が同じ表現に成った対と、違う種類が同じ表現に成った対を数える。
   現行で読めた要求（問いの読み v0 の欄）は別に出す。
(c) 別枠: 要求だけ人が正しく渡す。記録に残った事（読み・表の行）、既存で返せた事（有無・物）、
   表に欄の無い要求（大小・品名）はそのまま渡した時の止まり方を文字で残し、人が 物 に読み替えた時の答えは別に出す。開いた行も出す。
v1（517 節）: (c) のやり直しを c2 として足した。v0 では記録の 2 文とも入れ物が読めず、表が空だった（516 節）。
   c2 は 2 通り: 語順を替えた記録の文を読ませる / 読み（物・先・日・実行）を人が渡して表に入れる。b と c は v0 と同じ計算のまま残す。
乱数なし。
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import kotoyui_ask_entry_run as E  # noqa: E402
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402

VERSION = "要求の読みと品名の不足の比べ v1"
A, DAY, HEAD = "封筒", 13, "13日に封筒に"
RECORDS = {"前者（小さい物）": "13日に封筒に小さい物を入れた。", "後者（小さいしおり）": "13日に封筒に小さいしおりを入れた。"}
# 名前: (文, 人が置いた要求の種類)
ASKS = {
    "1 有無": (HEAD + "何か入れましたか？", "有無"),
    "2 物": (HEAD + "入れた物は何ですか？", "物"),
    "3 大小": (HEAD + "入れた物は大きかったですか？", "大小"),
    "4 品名": (HEAD + "入れた物の名前は何ですか？", "品名"),
    "5 品名・依頼": (HEAD + "入れた物の名前を教えてください。", "品名"),
    "6 報告": (HEAD + "入れた物は大きかった。", "報告"),
    "2 の言い換え 1": (HEAD + "入れたのは何ですか？", "物"),
    "2 の言い換え 2": (HEAD + "入れた物は何だった？", "物"),
}
# v1: 語順を替えた記録の文と、人が渡す読み
RECORDS2 = {"前者（小さい物）": "13日に小さい物を封筒に入れた。", "後者（小さいしおり）": "13日に小さいしおりを封筒に入れた。"}
HAND_READ = {"前者（小さい物）": dict(物="小さい物", 元=None, 先=A, 日=DAY, 実行=True, 否定=[]),
             "後者（小さいしおり）": dict(物="小さいしおり", 元=None, 先=A, 日=DAY, 実行=True, 否定=[])}
TABLE_FIELDS = ("物", "先", "日", "有無")  # 既存の答え方が受ける要求
LOOSE = ("aux", "cop", "punct", "mark")  # 3 つ目の表現で除く掛かり方
# 別枠の期待（人の判定の基準。道具は当否を付けない）
WANT = {"前者（小さい物）": {"有無": "有り", "物": "小さい物（部分回答で可）", "大小": "小さい", "品名": "品名不足"},
        "後者（小さいしおり）": {"有無": "有り", "物": "小さいしおり", "大小": "小さい", "品名": "しおり"}}


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return dict(止まった="%s: %s" % (type(e).__name__, e))


def shape(toks, is_q):
    """根と、直に掛かる語。→ 3 通りの表現（文字列）と、元の値。"""
    root = next((t for t in toks if t[3] == 0), None)
    if root is None:
        return dict(根=None, 直=[], 表現={"根だけ": "", "直の語も": "", "直の語（緩め）": ""})
    kids = {}
    for t in toks:
        kids.setdefault(t[3], []).append(t)
    direct = []
    for c in kids.get(root[0], []):
        case = [k[1] for k in kids.get(c[0], []) if k[4] == "case"]
        direct.append([c[1], c[4], "".join(case)])
    full = "%s|%s|問い=%s" % (root[1], ";".join("/".join(d) for d in direct), is_q)
    loose = "%s|%s|問い=%s" % (root[1], ";".join("/".join(d) for d in direct if d[1] not in LOOSE), is_q)
    return dict(根=[root[1], root[2]], 直=direct, 表現={"根だけ": root[1], "直の語も": full, "直の語（緩め）": loose})


def pairs(items, key):
    """items = {名前: (種類, 表現)}。同じ種類の対・違う種類の対のうち、同じ表現に成った対。"""
    same_kind = same_kind_hit = diff_kind = diff_kind_hit = 0
    merged, mixed = [], []
    for a, b in itertools.combinations(sorted(items), 2):
        ka, kb = items[a][0], items[b][0]
        eq = items[a][1][key] == items[b][1][key]
        if ka == kb:
            same_kind += 1
            same_kind_hit += eq
            if eq:
                merged.append([a, b])
        else:
            diff_kind += 1
            diff_kind_hit += eq
            if eq:
                mixed.append([a, b])
    return dict(同じ種類の対=same_kind, うち同じ表現=same_kind_hit, 違う種類の対=diff_kind, うち同じ表現に成った=diff_kind_hit,
                まとまった対=merged, 混ざった対=mixed, 表現の種類=len({v[1][key] for v in items.values()}))


def part_b(parse):
    out, items = {}, {}
    for name, (text, kind) in ASKS.items():
        toks = parse(text)
        qr = safe(lambda toks=toks: N.read_q(toks, True))
        is_q = bool(qr.get("問い"))
        sh = shape(toks, is_q)
        out[name] = dict(文=text, 人が置いた種類=kind, 解析=[list(t) for t in toks], 疑問判定=is_q, 現行で読めた要求=qr.get("欄"),
                         問いの読み={k: qr.get(k) for k in ("問い", "欄", "述語", "保留", "止まった") if k in qr}, **sh)
        items[name] = (kind, sh["表現"])
    return dict(文=out, 対の数え={k: pairs(items, k) for k in ("根だけ", "直の語も", "直の語（緩め）")})


def give(L, rows, field):
    """要求を手で渡す。表に欄の無い要求は、そのまま渡した時の止まり方を残す。"""
    q = dict(欄=field, 値=dict(物=None, 先=A, 日=DAY))
    if field == "有無":
        ref = X.refer(L, rows, q)
        return dict(答え=dict(有無=ref["答え"], 物=ref["物"]), 根拠=ref["根拠"], 開いた=[])
    an = Q.answer(L, rows, q)
    return dict(答え=an["表からの回答"], 根拠=None, 開いた=an["開いた"])


def requests(L, rows, rname):
    table = L.table()
    live = [x for x in table if x["状態"] == "有効"]
    res = dict(読み=[[x["行"], x["表"]["結果"], x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows],
               表の行=[{k: x[k] for k in sorted(x)} for x in table], 表の欄=sorted(table[0]) if table else [],
               物の文字に残る=dict(小さい=any("小さい" in str(x["物"]) for x in live), しおり=any("しおり" in str(x["物"]) for x in live)),
               要求={})
    for field in ("有無", "物", "大小", "品名"):
        item = dict(期待=WANT[rname][field], 既存が受ける要求=field in TABLE_FIELDS, そのまま渡す=safe(lambda field=field: give(L, rows, field)))
        if field not in TABLE_FIELDS:
            item["人が物に読み替えて渡す"] = safe(lambda: give(L, rows, "物"))
        res["要求"][field] = item
    return res


def part_c(parse, records=None):
    out = {}
    for rname, line in (records or RECORDS).items():
        def go(line=line, rname=rname):
            L, rows = T.build(parse, [line], True)
            return dict(文=line, 解析=[list(t) for t in parse(line)], **requests(L, rows, rname))
        out[rname] = safe(go)
    return out


def part_c_hand():
    out = {}
    for rname, read in HAND_READ.items():
        def go(read=read, rname=rname):
            L, rows = E.build([dict(read)])
            for x in rows:
                x["読み"]["否定"] = list(read["否定"])
            return dict(渡した読み=read, **requests(L, rows, rname))
        out[rname] = safe(go)
    return out


def run(parse):
    return dict(版=VERSION, b=part_b(parse), c=part_c(parse), c2={"語順を替えた文": part_c(parse, RECORDS2), "読みを人が渡す": part_c_hand()})


def lines_of(res):
    out = [dict(対の数え=res["b"]["対の数え"])]
    for name, v in res["b"]["文"].items():
        out.append(dict(文の名=name, 種類=v["人が置いた種類"], 根=v["根"], 直=v["直"], 疑問判定=v["疑問判定"], 現行で読めた要求=v["現行で読めた要求"]))
    for arm, group in [("c", res["c"])] + [("c2・" + k, v) for k, v in res["c2"].items()]:
        for rname, v in group.items():
            if "止まった" in v:
                out.append(dict(枠=arm, 記録=rname, 止まった=v["止まった"]))
                continue
            out.append(dict(枠=arm, 記録=rname, 読み=v["読み"], 表の欄=v["表の欄"], 物の文字に残る=v["物の文字に残る"]))
            for field, item in v["要求"].items():
                out.append(dict(枠=arm, 記録=rname, 要求=field, **item))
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
