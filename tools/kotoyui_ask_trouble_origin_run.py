"""行の値が、会話のどちらから来たか（元の記録か、返事か）を、保存する値だけで追えるかの観測（研究担当 #1401、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_origin_run.py --out 出力.json

本体も恒久の記憶も変えない。合わせ方も選び方も変えない（563〜565 節の道具をそのまま呼ぶ）。乱数なし。
見る物は 3 つ: 合わせる前の行の読み、返事の読み、合わせた後の読み。原文は読み直さない。
欄ごとの由来の分け方（人の手の決め 1 つ。物・先・日のそれぞれ）:
  肯定（元の行に合わせる）: 前に在り返事に無い = 元の行から ／ 前に無く返事に在る = 返事から ／ 両方に在り同じ = 両方（独立に合う）
                            ／ 両方に在り違う = 食い違い（後の値が前と同じなら、返事の値は捨てられた） ／ どちらにも無い = 欠けたまま
  否定（別の行に足す）    : 返事に在る = 返事が述べた（元の行と同じか違うかも書く） ／ 返事に無く足した行に在る = 元の行から補った ／ どちらにも無い = 欠けたまま
ここで言う由来は「会話のどちらから来たか」。入口の読みの「日の出所」（文の中のどこから取ったか）とは別の物。
場面は 6 つ（肯定／否定 × 会話から補う／返事が全部明示／別の日を明示）。記録と問いは 563 節と同じ。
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
import kotoyui_ask_trouble_swap_run as S  # noqa: E402

VERSION = "行の値の由来の観測 v0"
FIELDS = ("物", "先", "日")
MODE = "履歴なし"     # 選び方は見ない。合わせ方は列で変わらない
# 名 = (肯定か否定か, 由来の条件, 返事の文, 合わせ方)
SCENES = {
    "肯定・会話から補う": ("肯定", "補う", "消しゴムを入れたよ", "元の行"),
    "肯定・返事が全部明示": ("肯定", "明示", "18日、消しゴムを鞄に入れたよ", "元の行"),
    "肯定・別の日を明示": ("肯定", "別の日", "20日、消しゴムを鞄に入れたよ", "元の行"),
    "否定・会話から補う": ("否定", "補う", "消しゴムは入れていないよ", "別の行・補う"),
    "否定・返事が全部明示": ("否定", "明示", "18日、消しゴムは鞄に入れていないよ", "別の行・補う"),
    "否定・別の日を明示": ("否定", "別の日", "20日、消しゴムは鞄に入れていないよ", "別の行・補う"),
}
PAIRS = [("肯定・会話から補う", "肯定・返事が全部明示"), ("否定・会話から補う", "否定・返事が全部明示")]   # 同じ最終値に成るはずの対


def _has(v):
    return v not in (None, "")


def origin(kind, before, reply, after):
    """欄ごとの由来。before = 元の行の読み、reply = 返事の読み、after = 肯定は合わせた後の元の行、否定は足した行。"""
    out = {}
    for f in FIELDS:
        b, r, a = before.get(f), reply.get(f), (after or {}).get(f)
        if kind == "肯定":
            if _has(b) and _has(r):
                w = "両方（独立に合う）" if b == r else ("食い違い（返事の値は捨てられた）" if a == b else "食い違い（返事の値で上書き）")
            elif _has(b):
                w = "元の行から"
            elif _has(r):
                w = "返事から" if a == r else "返事に在るが行に入らなかった"
            else:
                w = "欠けたまま"
        else:
            if _has(r):
                w = "返事が述べた" + ("" if not _has(b) else ("（元の行と同じ）" if b == r else "（元の行と違う）"))
                if a != r:
                    w += "・足した行では別の値"
            elif _has(a):
                w = "元の行から補った"
            else:
                w = "欠けたまま"
        out[f] = dict(由来=w, 前=b, 返事=r, 後=a)
    return out


def one(parse, name, memory):
    kind, cond, text, way = SCENES[name]
    scene = dict(記録=[H.REC18], 手順=[("問い", H.Q18, H.V18), ("返事", text, way), ("問い", H.Q18, H.V18)])
    r = H.play(parse, name, scene, memory, H.MODES[MODE])
    first, rep, last = r["手順"]
    out = dict(種類=kind, 条件=cond, 返事の文=text, 合わせ方=way, 返事の読み=rep["返事の読み"], 返事の解析=rep["解析"], 宛先=rep["宛先"], 返事の結果=rep.get("返事の結果"),
               補った値=rep["補った値"], 履歴=r["履歴"], 前の行=first["表の行"], 後の行=last["表の行"],
               前の口=dict(答え=first["口の答え"], 値=first["口の値"], 印=first["印"]), 後の口=dict(答え=last["口の答え"], 値=last["口の値"], 印=last["印"]),
               後の問い=dict(選んだ解き方=last["選んだ解き方"], 形=last["形"], 受けられる行=last["受けられる行"], 欠けの点=last["欠けの点"]), 由来=None, 追えたか=False)
    if rep["宛先"] is None:
        out["追えない訳"] = "宛先が決まらなかった"
        return out
    n = rep["宛先"][0]
    before = next(x["読み"] for x in first["表の行"] if x["行"] == n)
    neg = way != "元の行" and bool(rep["返事の読み"].get("否定"))
    if neg:
        added = [x for x in last["表の行"] if x["行"] > len(first["表の行"])]
        after = added[0]["読み"] if len(added) == 1 else None
        out["足した行"] = [x["行"] for x in added]
    else:
        after = next(x["読み"] for x in last["表の行"] if x["行"] == n)
    out["合わせ方の実際"] = "別の行" if neg else "元の行"
    out["由来"] = origin("否定" if neg else "肯定", before, rep["返事の読み"], after)
    out["追えたか"] = after is not None
    out["元の行は保たれたか"] = {f: next(x["読み"] for x in last["表の行"] if x["行"] == n).get(f) == before.get(f) for f in FIELDS}
    out["別の日をかぶせた"] = (not neg) and out["由来"]["日"]["由来"].startswith("食い違い（返事の値は捨てられた）")
    out["履歴は日を見ずに書いた"] = bool(r["履歴"]) and _has(rep["返事の読み"].get("日")) and rep["返事の読み"].get("日") != before.get("日")
    return out


def run(parse):
    out = dict(版=VERSION, 止まった={}, 場面={}, 対={}, 数え={})
    base = R.safe(lambda: A.run(parse, S.SETS[K.START]))
    if "数え" not in base or base["数え"].get("止まった"):
        out["止まった"]["始まり"] = base.get("止まった") or base.get("数え", {}).get("止まった")
        return out
    memory = {n: dict(形=d["形"], how=d["解き方"]) for n, d in base["経験"].items()}
    ep = R.safe(lambda: K.episode(parse, K.ARMS["① 埋まる"], memory))
    if ep.get("残したか"):
        memory[K.KEPT_NAME] = dict(形=ep["残した物"]["形"], how=A.ASKING)
    for name in SCENES:
        r = R.safe(lambda name=name: one(parse, name, memory))
        if "由来" not in r:
            out["止まった"][name] = r.get("止まった")
        out["場面"][name] = r
    ok = {n: r for n, r in out["場面"].items() if r.get("由来")}
    for a, b in PAIRS:
        if a in ok and b in ok:
            fa, fb = [x["読み"] for x in ok[a]["後の行"]], [x["読み"] for x in ok[b]["後の行"]]
            out["対"]["%s／%s" % (a, b)] = dict(最後の行が同じ=fa == fb, 口の答えが同じ=ok[a]["後の口"]["答え"] == ok[b]["後の口"]["答え"], 印が同じ=ok[a]["後の口"]["印"] == ok[b]["後の口"]["印"],
                                              由来が違う欄=[f for f in FIELDS if ok[a]["由来"][f]["由来"] != ok[b]["由来"][f]["由来"]])
    out["数え"] = dict(追えた場面=[n for n, r in ok.items() if r["追えたか"]], 追えなかった場面=[n for n in SCENES if n not in ok or not ok[n]["追えたか"]],
                     別の日をかぶせた場面=[n for n, r in ok.items() if r["別の日をかぶせた"]], 履歴は日を見ずに書いた場面=[n for n, r in ok.items() if r["履歴は日を見ずに書いた"]],
                     元の行が変わった欄={n: [f for f, v in r["元の行は保たれたか"].items() if not v] for n, r in ok.items()},
                     後の口={n: dict(答え=r["後の口"]["答え"], 値=r["後の口"]["値"], 印=r["後の口"]["印"]) for n, r in ok.items()},
                     由来={n: {f: r["由来"][f]["由来"] for f in FIELDS} for n, r in ok.items()})
    return out


def lines_of(out):
    rows = [dict(止まった=out["止まった"])]
    if not out["数え"]:
        return rows
    rows.append(dict(数え=out["数え"], 対=out["対"]))
    for n, r in out["場面"].items():
        rows.append(dict(場面=n, **{k: v for k, v in r.items() if k != "返事の解析"}))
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
