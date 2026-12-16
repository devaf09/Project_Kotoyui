"""選んだ解き方を、返す値に繋ぐ最小の診断（研究担当 #1410、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_answer_run.py --out 出力.json

本体も恒久の記憶も変えない。新しい口も文の型も作らない。乱数なし。
返す値 = 473 節の口の値と根拠の行から、物・先・日・否定・根拠を並べるだけ。
条件（人の手の決め 1 つ）= 口の判断 c の根拠の行と、印 B を立てた行が、同じ行である事。「c と B が両方在る」だけ（併存）とは別に出して比べる。
  印 B を立てた行は、537 節の印 B の条件の写し（種類が否定、物の点が 同じ、違う点が無い）で引き直す。写しなので、引き直した行が在る事と印 B が立つ事が合うかを出力で確かめる。
列:
  経験なし          : 選び方を見ない。条件の値と、条件だけで返すなら何を返すかを全部の場面で出す。
  経験あり          : 人が 1 件渡す（主の場面の形、解き方の語「否定の報告を根拠とともに返す」）。教えた例の再現で、学習には数えない。
                      形は 絞る（572 節）／絞らない。選んだが条件が無い時は 止める／引き直す（その解き方を除いて取り出し直す）。
現行の口の答え、選んだ解き方、実際に返す値は別々に出す。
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
import kotoyui_ask_recall_cross_run as R  # noqa: E402
import kotoyui_ask_trouble_act_run as A  # noqa: E402
import kotoyui_ask_trouble_asked_run as H  # noqa: E402
import kotoyui_ask_trouble_keep_run as K  # noqa: E402
import kotoyui_ask_trouble_origin_run as O  # noqa: E402
import kotoyui_ask_trouble_recall_run as TR  # noqa: E402
import kotoyui_ask_trouble_swap_run as S  # noqa: E402

VERSION = "選んだ解き方を返す値に繋ぐ診断 v0"
RETURN = "否定の報告を根拠とともに返す"
GIVEN = "渡した経験（否定の報告）"
FIT = "す＋せ"
NEG20, NEG_BARE = "20日、消しゴムは鞄に入れていないよ", "消しゴムは入れていないよ"
TWO = ["20日、鉛筆を鞄に入れていない。", "消しゴムを入れていない。"]
MAIN_SCENE = "主 別の日を述べた否定・20日の問い"
# 名 = (記録の文, 手順, 見る問いの番号（問いだけを数えて 0 から）)
SCENES = {
    MAIN_SCENE: ([H.REC18], [("問い", H.Q18, H.V18), ("返事", NEG20, "別の行・補う"), ("問い", H.Q20, H.V20)], 1),
    "対照 日を述べない否定（補わない）・20日の問い": ([H.REC18], [("問い", H.Q18, H.V18), ("返事", NEG_BARE, "別の行"), ("問い", H.Q20, H.V20)], 1),
    "対照 別の日を述べた否定・18日の問い": ([H.REC18], [("問い", H.Q18, H.V18), ("返事", NEG20, "別の行・補う"), ("問い", H.Q18, H.V18)], 1),
    "追加 別の品の否定と、日も先も無い否定の 2 行・20日の問い": (TWO, [("問い", H.Q20, H.V20)], 0),
    "隠れる例 同じ日の否定（補う）・18日の問い": ([H.REC18], [("問い", H.Q18, H.V18), ("返事", NEG_BARE, "別の行・補う"), ("問い", H.Q18, H.V18)], 1),
}
# 555 節の 14 問のうち、渡した経験が広がりすぎる見込みの 3 つ（対照）
SPREAD = ("教えていない C・否定の記録", "教えていない C・予定の記録", "形の違い C・先が欠け")
# 人が置く期待（返して良いか）。採点だけに使う。
WANT_RETURN = {MAIN_SCENE: True}
COLS = {"絞る・止める": (True, False), "絞る・引き直す": (True, True), "絞らない・止める": (False, False), "絞らない・引き直す": (False, True)}


def all_scenes():
    out = dict(SCENES)
    for name in SPREAD:
        it, _ = A.scene(*A.ASKS[name])
        out["広がり %s" % name] = (list(it["場面の文"]), [("問い", it["問いの文"], it["値"])], 0)
    return out


def condition(q):
    """条件の値（選び方を見ない）。c の行 = 口の判断 c の根拠。B の行 = 印 B の条件の写しで引き直した行。"""
    val = q["口の値"] if isinstance(q["口の値"], dict) else {}
    c_rows = sorted(O.row_no(x) for x in (val.get("根拠") or [])) if val.get("判断") == "c" else []
    b_rows = sorted(O.row_no(c["行"]) for c in q["照らした行の細目"] if c["種類"] == "否定" and c["点"].get("物") == "同じ" and all(s != "違う" for s in c["点"].values()))
    mark_b = "B" in (q["印"] or [])
    same = [n for n in c_rows if n in b_rows]
    return dict(判断=val.get("判断"), c_の行=c_rows, B_の行=b_rows, 印B=mark_b, 写しと印が合う=mark_b == bool(b_rows), 併存=bool(c_rows) and mark_b, 同じ行=same)


def values(q, rows):
    """返す値（並べるだけ）。"""
    out = []
    for n in rows:
        r = next(x["読み"] for x in q["表の行"] if x["行"] == n)
        out.append(dict(物=r.get("物"), 先=r.get("先"), 日=r.get("日"), 否定=r.get("否定"), 根拠="S-%d" % n))
    return out


def view(parse, scene, memory, near):
    lines, steps, idx = scene
    r = H.play(parse, "場面", dict(記録=lines, 手順=steps), memory, dict(H.MODES["履歴なし"], 絞る=near), FIT)
    q = [s for s in r["手順"] if s["種類"] == "問い"][idx]
    return q, r


def run(parse):
    out = dict(版=VERSION, 止まった={}, 渡した経験=None, 場面={}, 数え={})
    base = R.safe(lambda: A.run(parse, S.SETS[K.START]))
    if "数え" not in base or base["数え"].get("止まった"):
        out["止まった"]["始まり"] = base.get("止まった") or base.get("数え", {}).get("止まった")
        return out
    plain = {n: dict(形=d["形"], how=d["解き方"]) for n, d in base["経験"].items()}
    near = {n: dict(形=d.get("絞った形") or d["形"], how=d["解き方"]) for n, d in base["経験"].items()}
    ep = R.safe(lambda: K.episode(parse, K.ARMS["① 埋まる"], plain))
    if ep.get("残したか"):
        plain[K.KEPT_NAME] = dict(形=ep["残した物"]["形"], how=A.ASKING)
        near[K.KEPT_NAME] = dict(形=ep["残した物"]["絞った形"], how=A.ASKING)
    scenes = all_scenes()
    seed = R.safe(lambda: view(parse, scenes[MAIN_SCENE], near, True)[0])
    if "形" not in seed:
        out["止まった"]["渡す経験"] = seed.get("止まった")
        return out
    given = dict(形={A.MAIN[0]: list(seed["形"])}, how=RETURN)
    out["渡した経験"] = dict(形=given["形"][A.MAIN[0]], 解き方=RETURN, 出所="主の場面の 20 日の問いの形（絞る）。解き方の語は人の渡し。教えた例の再現")
    for name, scene in scenes.items():
        def one(name=name, scene=scene):
            q0, r0 = view(parse, scene, near, True)
            cond = condition(q0)
            res = dict(記録=scene[0], 問い=q0["問いの文"], 現行の口=dict(答え=q0["口の答え"], 値=q0["口の値"], 印=q0["印"]), 表の行=q0["表の行"], 照らした行の細目=q0["照らした行の細目"], 履歴=r0["履歴"],
                       返事=[dict(文=s["返事の文"], 読み=s["返事の読み"], 宛先=s["宛先"], 補った値=s["補った値"]) for s in r0["手順"] if s["種類"] == "返事"],
                       記録の解析=r0["記録の解析"], 条件=cond,
                       経験なし=dict(選んだ解き方=q0["選んだ解き方"], 近い順=(q0["取り出し"] or {}).get("近い順"), 形=q0["形"], 絞る前の形=q0["絞る前の形"],
                                 併存だけで返すなら=values(q0, cond["c_の行"]) if cond["併存"] else [], 同じ行で返すなら=values(q0, cond["同じ行"])), 経験あり={})
            for label, (nr, redraw) in COLS.items():
                mem = dict(near if nr else plain, **{GIVEN: given})
                q, _ = view(parse, scene, mem, nr)
                chose = q["選んだ解き方"] == RETURN
                ret = values(q, cond["同じ行"]) if chose else []
                again = H.pick(q["形"], mem, skip=(RETURN,)) if chose and not ret and redraw else None
                dest = RETURN if ret else ((again or {}).get("解き方") if again else (None if chose else q["選んだ解き方"]))
                res["経験あり"][label] = dict(選んだ解き方=q["選んだ解き方"], 近い順=(q["取り出し"] or {}).get("近い順"), 形=q["形"], 条件が在る=bool(cond["同じ行"]), 実際に返す値=ret,
                                          条件が止めた=chose and not ret, 引き直し=again, 行き先=dest, 受けられる行=q["受けられる行"], こちらから聞く行=q["こちらから聞く行"] if dest == A.ASKING else [])
            return res
        r = R.safe(one)
        if "条件" not in r:
            out["止まった"][name] = r.get("止まった")
        out["場面"][name] = r
    ok = {n: r for n, r in out["場面"].items() if "条件" in r}
    out["数え"] = dict(
        条件={n: dict(判断=r["条件"]["判断"], c_の行=r["条件"]["c_の行"], B_の行=r["条件"]["B_の行"], 併存=r["条件"]["併存"], 同じ行=r["条件"]["同じ行"], 写しと印が合う=r["条件"]["写しと印が合う"]) for n, r in ok.items()},
        写しと印が合わない場面=[n for n, r in ok.items() if not r["条件"]["写しと印が合う"]],
        併存だけなら返す場面=[n for n, r in ok.items() if r["条件"]["併存"]], 同じ行なら返す場面=[n for n, r in ok.items() if r["条件"]["同じ行"]],
        併存と同じ行で分かれる場面=[n for n, r in ok.items() if r["条件"]["併存"] != bool(r["条件"]["同じ行"])],
        期待と違う場面=dict(併存=[n for n, r in ok.items() if r["条件"]["併存"] != WANT_RETURN.get(n, False)], 同じ行=[n for n, r in ok.items() if bool(r["条件"]["同じ行"]) != WANT_RETURN.get(n, False)]),
        経験なしの選び方={n: r["経験なし"]["選んだ解き方"] for n, r in ok.items()},
        経験あり={label: dict(選んだ解き方={n: r["経験あり"][label]["選んだ解き方"] for n, r in ok.items()}, 行き先={n: r["経験あり"][label]["行き先"] for n, r in ok.items()},
                          返した場面=[n for n, r in ok.items() if r["経験あり"][label]["実際に返す値"]], 条件が止めた場面=[n for n, r in ok.items() if r["経験あり"][label]["条件が止めた"]],
                          期待と違う場面=[n for n, r in ok.items() if bool(r["経験あり"][label]["実際に返す値"]) != WANT_RETURN.get(n, False)],
                          経験なしで聞く行が在ったのに無く成った場面=[n for n, r in ok.items() if r["経験なし"]["選んだ解き方"] == A.ASKING and r["経験あり"][label]["受けられる行"] and r["経験あり"][label]["行き先"] != A.ASKING]) for label in COLS},
        口の答えは列で変わらない=True)   # 作りの上の定数（口は選び方を見ない）。測った結果ではない
    return out


def lines_of(out):
    rows = [dict(止まった=out["止まった"], 渡した経験=out["渡した経験"])]
    if not out["数え"]:
        return rows
    rows.append(dict(数え=out["数え"]))
    for n, r in out["場面"].items():
        if "条件" in r:
            rows.append(dict(場面=n, **{k: v for k, v in r.items() if k != "記録の解析"}))
    return rows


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
