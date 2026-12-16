"""有無の要求を、表から引く口と参照の口のどちらへ渡すと、今在る記録から何に答えられるかを並べる（研究担当 #1335、測る側の claude、1 回）。

  python tools/kotoyui_ask_exist_route_run.py --out 出力.json

本体は変えない。2 つの部を残す。
  前の材料: 467 節・471 節の有無の問い 8 個（472 節の道具と同じ読み・同じ作り方）。2 つの口の答えと、当時固定した正しい答えの分け方を並べる。
  今回の材料: 場面 4 つ・問い 10 個。型は 物だけ／先だけ／両方／該当なし。
    甲段（現行・自然文）: 問いの文を読みに通し、届いた先まで。読めない問いは未対応と書く。
    乙段（別枠・正しい要求の手渡し）: 欄=有無 と 物・先・日 を手で渡し、2 つの口の答え・物・根拠・開いた行を並べる。
      「入れましたか」と名を挙げて確かめる問いも、欄=有無 に物・先を全部埋めて渡す（新しい手置き）。
    振り分け（別枠の試し）: 物が在れば表から引く口、物が空なら参照の口。
答えは 3 つの側に分けて数える: 有りの側／無し／どちらでもない（表に無い・不明・実行不明）。記録が無い事は否定の証拠にしない。
人の期待は並べるだけで、道具は当否を付けない。乱数なし。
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
import kotoyui_ask_question_unseen_run as U  # noqa: E402
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_search_to_diff_run as S  # noqa: E402
import kotoyui_ask_unseen2_run as V  # noqa: E402

VERSION = "有無の要求の渡し先の診断 v0"
DAY = 13
THING, A, B, C = "小さいしおり", "封筒", "鞄", "缶"
ASK_THING = "13日の朝、小さいしおりを何かに入れましたか？"
SCENES = {
    "場面 1": [D.FIRST],
    "場面 2": list(E.SCENE),
    "場面 3": [D.FIRST, S.OTHER_THING],
    "場面 4": [D.LATERS["夕方・小さいしおり"][0]],
}
# 名前: (場面, 型, 問いの文, 手渡す値（物・先・日）, 人の期待)
ASKS = {
    "1-1 物だけ": ("場面 1", "物だけ", ASK_THING, (THING, None, DAY), "有り"),
    "2-1 先だけ・記録あり": ("場面 2", "先だけ", "13日に封筒に何か入れましたか", (None, A, DAY), "有り"),
    "2-2 先だけ・物の名が不明の保留": ("場面 2", "先だけ", "13日に鞄に何か入れましたか", (None, B, DAY), "有り（物の名は不明）"),
    "2-3 該当なし": ("場面 2", "該当なし", "13日に缶に何か入れましたか", (None, C, DAY), "分からない（記録が無い。否定ではない）"),
    "3-1 両方・日なし": ("場面 3", "両方", "小さいしおりを封筒に入れましたか？", (THING, A, None), "有りと言わない（封筒に入れた記録は無い。別の行を根拠にしない。否定もしない）"),
    "3-2 両方・日あり": ("場面 3", "両方", "13日の朝、小さいしおりを封筒に入れましたか？", (THING, A, DAY), "有りと言わない（同上）"),
    "3-3 物だけ": ("場面 3", "物だけ", ASK_THING, (THING, None, DAY), "有り（根拠は 1 行目だけ）"),
    "3-4 先だけ": ("場面 3", "先だけ", "13日に封筒に何か入れましたか", (None, A, DAY), "有り（薄い手紙）"),
    "4-1 物だけ・朝を問う": ("場面 4", "物だけ", ASK_THING, (THING, None, DAY), "朝については分からない（夕方の記録だけ）"),
    "4-2 先だけ・朝を問う": ("場面 4", "先だけ", "13日の朝、封筒に何か入れましたか？", (None, A, DAY), "朝については分からない（夕方の記録だけ）"),
}


def side(ans):
    """答えを 3 つの側に分ける。"""
    a = ans.get("有無") if isinstance(ans, dict) else ans
    if isinstance(a, str) and a.startswith("有り"):
        return "有りの側"
    return "無し" if a == "無し" else "どちらでもない"


def table_hits(L, q):
    known = {k: v for k, v in q["値"].items() if v not in (None, "")}
    return [x["ID"] for x in L.table() if x["状態"] == "有効" and all(x[Q.TABLE[k]] == v for k, v in known.items())]


def both(L, rows, q):
    an = R.safe(lambda: Q.answer(L, rows, q))
    rf = R.safe(lambda: X.refer(L, rows, q))
    a = dict(答え=an.get("表からの回答", an.get("止まった")), 表で合った行=R.safe(lambda: table_hits(L, q)), 開いた行=an.get("開いた"))
    a["側"] = side(a["答え"])
    r = dict(答え=rf.get("答え", rf.get("止まった")), 物=rf.get("物"), 根拠=rf.get("根拠"), 判断=rf.get("判断"))
    r["側"] = side(r["答え"])
    use = "表から引く口" if q["値"].get("物") not in (None, "") else "参照の口"
    return dict(表から引く口=a, 参照の口=r, 振り分け=dict(使った口=use, 側=(a if use == "表から引く口" else r)["側"], 答え=(a if use == "表から引く口" else r)["答え"]))


def natural(parse, L, rows, text):
    qr = R.safe(lambda: N.read_q(parse(text), True))
    if "止まった" in qr:
        return dict(段="例外", 問いの読み=qr)
    out = dict(段=E.stage(qr), 問いの読み=qr)
    if qr.get("問い") and qr.get("欄"):
        out["届いた先"] = R.safe(lambda: E.reach(L, rows, dict(欄=qr["欄"], 値=qr["値"])))
    else:
        out["届いた先"] = "未対応（読めない）"
    return out


def old_material(parse):
    out = {}
    for key, (lines, qs) in dict(U=(U.LEDGER, U.QUESTIONS), V=(V.LEDGER, V.QUESTIONS)).items():
        L, rows = X.build(parse, lines)
        for name, s, *_ in qs:
            if name not in X.TRUTH:
                continue
            qr = Q.read_q(parse(s))
            if not (qr["問い"] and qr["欄"] == "有無"):
                out[name] = dict(正しい答えの分け方=X.TRUTH[name], 読めた=False)
                continue
            q = dict(欄="有無", 値=qr["値"])
            kind = "両方" if q["値"].get("物") and q["値"].get("先") else ("物だけ" if q["値"].get("物") else ("先だけ" if q["値"].get("先") else "どちらも無い"))
            out[name] = dict(正しい答えの分け方=X.TRUTH[name], 読めた=True, 読めた型=kind, **both(L, rows, q))
    return out


def run(parse):
    res = dict(版=VERSION, 前の材料=R.safe(lambda: old_material(parse)), 場面={}, 問い={}, 数え={})
    built = {}
    for name, lines in SCENES.items():
        v = R.safe(lambda lines=lines: T.build(parse, lines, True))
        if isinstance(v, dict):
            res["場面"][name] = v
            continue
        L, rows = v
        built[name] = (L, rows)
        res["場面"][name] = dict(行=[[x["行"], x["表"]["結果"], x["表"].get("足りない"), x["読み"]["物"], x["読み"]["先"], x["読み"]["日"]] for x in rows],
                               表=[[x["ID"], x["物"], x["入れ物"], x["日"], x["状態"]] for x in L.table()])
    for name, (scene, kind, text, (thing, dst, day), want) in ASKS.items():
        v = dict(場面=scene, 型=kind, 文=text, 人の期待=want)
        if scene in built:
            L, rows = built[scene]
            v["甲段"] = natural(parse, L, rows, text)
            v["乙段"] = dict(渡した要求=dict(欄="有無", 値=dict(物=thing, 先=dst, 日=day)), **both(L, rows, dict(欄="有無", 値=dict(物=thing, 先=dst, 日=day))))
        else:
            v["止まった"] = "場面が作れない"
        res["問い"][name] = v
    for way in ("表から引く口", "参照の口", "振り分け"):
        g = {}
        for name, v in res["問い"].items():
            g.setdefault(v.get("乙段", {}).get(way, {}).get("側"), []).append(name)
        res["数え"][way] = g
    return res


def lines_of(res):
    out = [dict(数え=res["数え"]), dict(場面=res["場面"])]
    old = res["前の材料"]
    for name, v in (old.items() if "止まった" not in old else [("前の材料", old)]):
        out.append(dict(前の材料=name, **{k: v.get(k) for k in ("正しい答えの分け方", "読めた", "読めた型", "表から引く口", "参照の口", "振り分け", "止まった") if k in v}))
    for name, v in res["問い"].items():
        out.append(dict(問い=name, **{k: v.get(k) for k in ("型", "人の期待", "甲段", "乙段", "止まった") if k in v}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import kotoyui_parser as KP
    res = run(KP.make())
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12])).encode("utf-8"))
    for x in lines_of(res):
        o.write((json.dumps(x, ensure_ascii=False, default=str) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
