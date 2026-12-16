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

VERSION = "行の値の由来の観測 v2"  # v2（572 節、研究担当 #1407）: 形に入れる保留の行を絞る前後の比べを足す。  # v1（570 節、研究担当 #1404）: 合わせる前の見比べ 3 通り × 履歴の有無、20 日の問いを足す。v0 と同じ値は 旧・履歴なし の所
FIELDS = ("物", "先", "日")
MODE = "履歴なし"     # v0 の見方
HIST = ("履歴なし", "履歴あり")
# 人が置く、返事が述べた欄（読めたかを確かめる為だけに使う）
STATED = {"補う": ("物",), "明示": ("物", "先", "日"), "別の日": ("物", "先", "日")}
# 名 = (肯定か否定か, 由来の条件, 返事の文, 合わせ方)
SCENES = {
    "肯定・会話から補う": ("肯定", "補う", "消しゴムを入れたよ", "元の行"),
    "肯定・返事が全部明示": ("肯定", "明示", "18日、消しゴムを鞄に入れたよ", "元の行"),
    "肯定・別の日を明示": ("肯定", "別の日", "20日、消しゴムを鞄に入れたよ", "元の行"),
    "否定・会話から補う": ("否定", "補う", "消しゴムは入れていないよ", "別の行・補う"),
    "否定・返事が全部明示": ("否定", "明示", "18日、消しゴムは鞄に入れていないよ", "別の行・補う"),
    "否定・別の日を明示": ("否定", "別の日", "20日、消しゴムは鞄に入れていないよ", "別の行・補う"),
}
# 省略（先・日が空の否定の行）と食い違いを分ける為の対照（6 場面の外）
EXTRA = {"対照 否定・補わない": ("否定", "補う", "消しゴムは入れていないよ", "別の行")}
NEAR_FIT = "す＋せ"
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


def ask_view(s):
    return dict(問い=s["問いの文"], 答え=s["口の答え"], 値=s["口の値"], 印=s["印"], 選んだ解き方=s["選んだ解き方"], 近い順=(s["取り出し"] or {}).get("近い順"), 形=s["形"], 絞る前の形=s["絞る前の形"], 形に残す行=s["形に残す行"], 照らした行=s["照らした行"],
                受けられる行=s["受けられる行"], こちらから聞く行=s["こちらから聞く行"], 履歴で除いた=s["履歴で除いた"], 欠けの点=s["欠けの点"], 表の行=s["表の行"])


def row_no(x):
    return int(str(x).split("-")[-1])


def pending_kept(q):
    """形に残す行のうち、保留の行の番号（受けられる行と比べる為。記録の行は受けられる行に入らないので除く）。"""
    pend = {r["行"] for r in q["表の行"] if r["結果"] != "記録"}
    return sorted(n for n in (row_no(x) for x in q["形に残す行"]) if n in pend)


def one(parse, name, memory, fit="旧", hist=MODE, near=False):
    kind, cond, text, way = dict(SCENES, **EXTRA)[name]
    scene = dict(記録=[H.REC18], 手順=[("問い", H.Q18, H.V18), ("返事", text, way), ("問い", H.Q18, H.V18), ("問い", H.Q20, H.V20)])
    r = H.play(parse, name, scene, memory, dict(H.MODES[hist], 絞る=near), fit)
    first, rep, last, other = r["手順"]
    out = dict(種類=kind, 条件=cond, 返事の文=text, 合わせ方=way, 返事の読み=rep["返事の読み"], 返事の解析=rep["解析"], 宛先=rep["宛先"], 返事の結果=rep.get("返事の結果"),
               補った値=rep["補った値"], 履歴=r["履歴"], 前の行=first["表の行"], 後の行=last["表の行"],
               前の口=dict(答え=first["口の答え"], 値=first["口の値"], 印=first["印"]), 後の口=dict(答え=last["口の答え"], 値=last["口の値"], 印=last["印"]),
               後の問い=dict(選んだ解き方=last["選んだ解き方"], 形=last["形"], 受けられる行=last["受けられる行"], 欠けの点=last["欠けの点"]), 見比べ=rep.get("見比べ"), 合わない欄=rep.get("合わない欄"), 合わせずに別の行=rep.get("合わせずに別の行"),
               問い18=ask_view(last), 問い20=ask_view(other), 由来=None, 追えたか=False)
    out["述べた欄で読めなかった物"] = [f for f in STATED[cond] if not _has(rep["返事の読み"].get(f))]
    if rep["宛先"] is None:
        out["追えない訳"] = "宛先が決まらなかった"
        return out
    n = rep["宛先"][0]
    before = next(x["読み"] for x in first["表の行"] if x["行"] == n)
    neg = len(last["表の行"]) > len(first["表の行"])      # 別の行に足したか（否定、または見比べで合わなかった肯定）
    if neg:
        added = [x for x in last["表の行"] if x["行"] > len(first["表の行"])]
        after = added[0]["読み"] if len(added) == 1 else None
        out["足した行"] = [x["行"] for x in added]
    else:
        after = next(x["読み"] for x in last["表の行"] if x["行"] == n)
    out["合わせ方の実際"] = "別の行" if neg else "元の行"
    out["由来"] = origin("否定" if neg else "肯定", before, rep["返事の読み"], after)
    out["追えたか"] = after is not None and not out["述べた欄で読めなかった物"]      # 述べた欄が読めていない時は、追えたと数えない
    out["元の行は保たれたか"] = {f: next(x["読み"] for x in last["表の行"] if x["行"] == n).get(f) == before.get(f) for f in FIELDS}
    out["別の日をかぶせた"] = (not neg) and out["由来"]["日"]["由来"].startswith("食い違い（返事の値は捨てられた）")
    differs = _has(rep["返事の読み"].get("日")) and rep["返事の読み"].get("日") != before.get("日")
    out["履歴は日を見ずに書いた"] = bool(r["履歴"]) and differs and not r["履歴"][-1].get("宛先が合わない")
    return out


def run(parse):
    out = dict(版=VERSION, 止まった={}, 場面={}, 対={}, 数え={})
    base = R.safe(lambda: A.run(parse, S.SETS[K.START]))
    if "数え" not in base or base["数え"].get("止まった"):
        out["止まった"]["始まり"] = base.get("止まった") or base.get("数え", {}).get("止まった")
        return out
    memory = {n: dict(形=d["形"], how=d["解き方"]) for n, d in base["経験"].items()}
    memory_near = {n: dict(形=d.get("絞った形") or d["形"], how=d["解き方"]) for n, d in base["経験"].items()}     # 経験にも同じ処理を通す
    ep = R.safe(lambda: K.episode(parse, K.ARMS["① 埋まる"], memory))
    if ep.get("残したか"):
        memory[K.KEPT_NAME] = dict(形=ep["残した物"]["形"], how=A.ASKING)
        memory_near[K.KEPT_NAME] = dict(形=ep["残した物"]["絞った形"], how=A.ASKING)
    out["経験の形"] = {n: dict(解き方=m["how"], 形=m["形"][A.MAIN[0]], 絞った形=memory_near[n]["形"][A.MAIN[0]], 同じ=m["形"] == memory_near[n]["形"]) for n, m in memory.items()}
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
    # 570 節: 合わせる前の見比べ 3 通り × 履歴の有無
    out["見比べ"] = {}
    for name in SCENES:
        cell = {}
        for fit in H.FITS:
            for hist in HIST:
                r = R.safe(lambda name=name, fit=fit, hist=hist: one(parse, name, memory, fit, hist))
                if "問い18" not in r:
                    out["止まった"]["%s・%s・%s" % (name, fit, hist)] = r.get("止まった") or r.get("追えない訳")
                cell["%s・%s" % (fit, hist)] = r
        out["見比べ"][name] = cell
    key = lambda r: json.dumps([r.get("後の行"), r.get("履歴"), r.get("問い18"), r.get("問い20")], ensure_ascii=False, default=str, sort_keys=True)  # noqa: E731
    out["数え"]["見比べ"] = dict(
        三通りで違いが出た場面=[n for n, c in out["見比べ"].items() if len({key(r) for r in c.values()}) > 1],
        合わない欄={n: c["旧・履歴なし"].get("合わない欄") for n, c in out["見比べ"].items()},
        見比べの結果={n: c["旧・履歴なし"].get("見比べ") for n, c in out["見比べ"].items()},
        かぶせた={k: [n for n, c in out["見比べ"].items() if c[k].get("別の日をかぶせた")] for k in ["%s・%s" % (f, h) for f in H.FITS for h in HIST]},
        履歴が宛先を誤った={k: [n for n, c in out["見比べ"].items() if c[k].get("履歴は日を見ずに書いた")] for k in ["%s・%s" % (f, h) for f in H.FITS for h in HIST]},
        問い18で聞く行={k: {n: (c[k].get("問い18") or {}).get("こちらから聞く行") for n, c in out["見比べ"].items()} for k in ["%s・%s" % (f, h) for f in H.FITS for h in HIST]})
    # 572 節: 形に入れる保留の行を絞る前後（す＋せ、履歴の有無を揃える）
    out["絞る"] = {}
    for name in list(SCENES) + list(EXTRA):
        cell = {}
        for hist in HIST:
            for near in (False, True):
                r = R.safe(lambda name=name, hist=hist, near=near: one(parse, name, memory_near if near else memory, NEAR_FIT, hist, near))
                if "問い18" not in r:
                    out["止まった"]["絞る・%s・%s・%s" % (name, hist, near)] = r.get("止まった") or r.get("追えない訳")
                cell["%s・%s" % (hist, "絞る" if near else "絞らない")] = r
        out["絞る"][name] = cell

    def kind_of(q):
        if q["選んだ解き方"] != A.ASKING:
            return q["選んだ解き方"]
        if q["こちらから聞く行"]:
            return "聞く（聞く行あり）"
        return "聞く（返答済みで止めた）" if q["受けられる行"] else "聞く（空振り）"

    rows = {}
    for name, cell in out["絞る"].items():
        for hist in HIST:
            a, b = cell["%s・絞らない" % hist], cell["%s・絞る" % hist]
            if "問い18" not in a or "問い18" not in b:
                continue
            for ask in ("問い18", "問い20"):
                qa, qb = a[ask], b[ask]
                rows["%s・%s・%s" % (name, hist, ask)] = dict(
                    前=kind_of(qa), 後=kind_of(qb), 前の値=(qa["近い順"] or [None])[:2], 後の値=(qb["近い順"] or [None])[:2], 形が変わった=qa["形"] != qb["形"], 前の形=qa["形"], 後の形=qb["形"],
                    口が変わった=[qa["答え"], qa["値"], qa["印"]] != [qb["答え"], qb["値"], qb["印"]], 答え=qb["答え"], 印=qb["印"], 行が変わった=qa["表の行"] != qb["表の行"],
                    照らした行=qb["照らした行"], 形に残す行=qb["形に残す行"], 残す保留の行=pending_kept(qb), 受けられる行=qb["受けられる行"], 聞く行の前後=[qa["こちらから聞く行"], qb["こちらから聞く行"]],
                    対照=name in EXTRA)

    def tally(rs):
        return dict(
            空振り={h: dict(前=[k for k, v in rs.items() if "・%s・" % h in k and v["前"] == "聞く（空振り）"], 後=[k for k, v in rs.items() if "・%s・" % h in k and v["後"] == "聞く（空振り）"]) for h in HIST},
            聞く行が減った問い=[k for k, v in rs.items() if len(v["聞く行の前後"][1]) < len(v["聞く行の前後"][0])],
            口が変わった問い=[k for k, v in rs.items() if v["口が変わった"]], 行が変わった問い=[k for k, v in rs.items() if v["行が変わった"]],
            形が変わった問い=[k for k, v in rs.items() if v["形が変わった"]],
            残す保留の行と受けられる行が違う問い=[k for k, v in rs.items() if sorted(v["残す保留の行"]) != sorted(x[0] for x in v["受けられる行"])])

    out["数え"]["絞る"] = dict(問いごと=rows, 六場面=tally({k: v for k, v in rows.items() if not v["対照"]}), 対照=tally({k: v for k, v in rows.items() if v["対照"]}),
                           経験の形が変わった物=[n for n, e in out["経験の形"].items() if not e["同じ"]])
    return out


def lines_of(out):
    rows = [dict(止まった=out["止まった"])]
    if not out["数え"]:
        return rows
    rows.append(dict(数え=out["数え"], 対=out["対"]))
    for n, r in out["場面"].items():
        rows.append(dict(場面=n, **{k: v for k, v in r.items() if k != "返事の解析"}))
    rows.append(dict(経験の形=out.get("経験の形")))
    for n, c in out.get("絞る", {}).items():
        for k, r in c.items():
            rows.append(dict(場面=n, 絞る列=k, 履歴=r.get("履歴"), 後の行=r.get("後の行"), 問い18=r.get("問い18"), 問い20=r.get("問い20")))
    for n, c in out.get("見比べ", {}).items():
        for k, r in c.items():
            rows.append(dict(場面=n, 列=k, **{f: r.get(f) for f in ("見比べ", "合わない欄", "合わせずに別の行", "履歴", "由来", "別の日をかぶせた", "履歴は日を見ずに書いた", "元の行は保たれたか", "述べた欄で読めなかった物", "問い18", "問い20")}))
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
