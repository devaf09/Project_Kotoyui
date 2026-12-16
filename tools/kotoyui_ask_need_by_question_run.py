"""同じ差でも、質問が変わると確認の要否が変わるかを見る最小の対照（研究担当 #1332、測る側の claude、1 回）。

  python tools/kotoyui_ask_need_by_question_run.py --out 出力.json

本体は変えない。初報 1 つ × 後の報 4 つ（再掲／同じ朝・封筒／夕方・封筒／同じ朝・大きいしおり）× 問い 2 つ（有無／先）= 8 通り。
3 つの段を分けて残す:
  甲段（現行・自然文）: 問いの文を読みに通し、届いた所まで。届かない段の先は未測定。
  乙段（現行・手渡し）: 要求（欄と、物・日）を手で渡して、既存の 3 つの口に通す。
    表から引く口（answer）、所在の口（at。先の問いだけ）、参照の口（refer。有無の問いだけ）。聞き返しの口に渡る物（開いた行）も残す。
  丙段（別枠・差からの決め）: 530 節と同じ点ごとの差を使い、道具側の 4 つの決め方で「確認が要る」を出す。
    甲: 差が 1 つでも在れば確認。乙: 要求の欄に差が在る時だけ。丙: 乙で、他の点が全部同じ時だけ。
    問い照らし: 問いの文と各行を比べ、中心の語・付く語・時の句が全部同じ行を「問いの相手」とし、相手の行どうしで要求の欄の値が 2 つ以上在る時だけ確認。
人の期待は並べるだけで、道具は当否を付けない。返事の文は作らない。乱数なし。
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
import kotoyui_ask_diff_points_run as D  # noqa: E402
import kotoyui_ask_exist_ref_run as X  # noqa: E402
import kotoyui_ask_loss_stage_run as T  # noqa: E402
import kotoyui_ask_np_dst_run as N  # noqa: E402
import kotoyui_ask_question_entry_run as E  # noqa: E402
import kotoyui_ask_question_read_run as Q  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402

VERSION = "質問ごとの確認の要否の診断 v0"
DAY = 13
FIRST = D.FIRST
LATERS = {
    "再掲": (FIRST, "同じ報の繰り返し"),
    "同じ朝・封筒": (D.LATERS["朝・小さいしおり"][0], "同じ一回の再報（人の仮定）"),
    "夕方・封筒": (D.LATERS["夕方・小さいしおり"][0], "移動（別の出来事）"),
    "同じ朝・大きいしおり": (D.LATERS["朝・大きいしおり"][0], "別物（人の仮定）"),
}
ASKS = {"有無": "13日の朝、小さいしおりを何かに入れましたか？", "先": "13日の朝、小さいしおりをどこに入れましたか？"}
WANT = {("有無", k): "有り。確認は要らない" for k in LATERS}
WANT.update({("先", k): "朝の鞄。確認は要らない" for k in LATERS})
WANT[("先", "同じ朝・封筒")] = "確認が要る（鞄か封筒か）"
OTHERS = {"先": ("中心の語", "付く語", "時の句", "時刻の語", "日")}
MATCH = ("中心の語", "付く語", "時の句")


def decide(field, diffs):
    """差からの 3 つの決め方。field は要求の欄（有無の問いは点に無いので None）。返すのは 確認が要るか。"""
    any_diff = any(v != "同じ" for v in diffs.values())
    on_field = field is not None and diffs.get(field) != "同じ"
    rest_same = field is not None and all(diffs.get(p) == "同じ" for p in OTHERS.get(field, ()))
    return dict(甲=any_diff, 乙=on_field, 丙=on_field and rest_same)


def by_question(field, qfr, frs):
    """問いの文と各行を比べる。frs: {番号: 断片}。"""
    if not qfr.get("中心の語"):
        return dict(未測定="問いの断片が取れない")
    cmp = {i: {p: D.diff(qfr[p], f[p]) for p in MATCH} for i, f in frs.items()}
    mates = [i for i, c in cmp.items() if all(v == "同じ" for v in c.values())]
    vals = sorted({str(frs[i][field]) for i in mates}) if field else []
    return dict(問いとの差=cmp, 問いの相手=mates, 要求の欄の値=vals, 確認=len(vals) > 1)


def hand(L, rows, thing, name):
    q = dict(欄=name, 値=dict(物=thing, 先=None, 日=DAY))
    an = R.safe(lambda: Q.answer(L, rows, q))
    out = dict(渡した要求=q, 表から引く口=an.get("表からの回答", an.get("止まった")), 聞き返しの口に渡る行=an.get("開いた"))
    if name == "先":
        at = R.safe(lambda: L.at(thing, DAY))
        out["所在の口"] = dict(結果=at.get("結果"), 答え=at.get("答え"), 根拠=[list(r) for r in at.get("根拠", [])], 止まった=at.get("止まった"))
    else:
        out["参照の口"] = R.safe(lambda: X.refer(L, rows, q))
    return out


def natural(parse, L, rows, text):
    toks = parse(text)
    qr = R.safe(lambda: N.read_q(toks, True))
    out = dict(解析=[list(t) for t in toks], 問いの読み=qr)
    if "止まった" in qr:
        out["段"] = "例外"
        return out
    out["段"] = E.stage(qr)
    if qr.get("問い") and qr.get("欄"):
        out["届いた先"] = R.safe(lambda: E.reach(L, rows, dict(欄=qr["欄"], 値=qr["値"])))
    else:
        out["届いた先"] = "未測定（届かない）"
    return out


def one(parse, later):
    lines = [FIRST, later]
    L, rows = T.build(parse, lines, True)
    out = dict(文=lines, 読み=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows],
               表の行=[[x["ID"], x["物"], x["入れ物"], x["日"], x["種類"], x["状態"]] for x in L.table()])
    thing = rows[0]["読み"]["物"] if rows else None
    frs = {"S-%d" % (i + 1): D.fragments(parse(s), rows[i]["読み"] if i < len(rows) else {}) for i, s in enumerate(lines)}
    diffs = {p: D.diff(frs["S-1"][p], frs["S-2"][p]) for p in D.POINTS}
    out["差"] = diffs
    out["対"] = {p: [frs["S-1"][p], frs["S-2"][p]] for p in D.POINTS}
    out["問い"] = {}
    for name, text in ASKS.items():
        field = "先" if name == "先" else None
        qfr = D.fragments(parse(text), {})
        out["問い"][name] = dict(甲段=natural(parse, L, rows, text), 乙段=hand(L, rows, thing, name),
                                丙段=dict(差からの決め=decide(field, diffs), 問い照らし=by_question(field, qfr, frs),
                                         問いの断片={p: qfr[p] for p in MATCH + ("時刻の語",)}))
    return out


def run(parse):
    res = dict(版=VERSION, 問いの文=ASKS, 組={}, 数え={})
    for name, (later, want) in LATERS.items():
        v = R.safe(lambda later=later: one(parse, later))
        v["人の想定"] = want
        v["人の期待"] = {a: WANT[(a, name)] for a in ASKS}
        res["組"][name] = v
    for a in ASKS:
        c = {}
        for way in ("甲", "乙", "丙"):
            c[way] = [n for n, v in res["組"].items() if v.get("問い", {}).get(a, {}).get("丙段", {}).get("差からの決め", {}).get(way)]
        c["問い照らし"] = [n for n, v in res["組"].items() if v.get("問い", {}).get(a, {}).get("丙段", {}).get("問い照らし", {}).get("確認")]
        c["甲段の段"] = {n: v.get("問い", {}).get(a, {}).get("甲段", {}).get("段") for n, v in res["組"].items()}
        res["数え"][a] = dict(確認が要るとした組=c)
    return res


def lines_of(res):
    out = [dict(数え=res["数え"])]
    for name, v in res["組"].items():
        out.append(dict(組=name, **{k: v.get(k) for k in ("人の想定", "読み", "差", "止まった") if k in v}))
        for a, x in v.get("問い", {}).items():
            n = x["甲段"]
            out.append(dict(組=name, 問い=a, 人の期待=v["人の期待"][a], 甲段=dict(段=n.get("段"), 問いの読み=n.get("問いの読み"), 届いた先=n.get("届いた先")),
                            乙段=x["乙段"], 丙段=x["丙段"]))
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
        o.write((json.dumps(x, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
