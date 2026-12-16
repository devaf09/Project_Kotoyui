"""確認の結末を、埋まった時も埋まらなかった時も診断用の写しに残せるかの観測（研究担当 #1416 の（に）、測る側の claude、1 回）。

  python tools/kotoyui_ask_trouble_outcome_run.py --out 出力.json

本体も恒久の記憶も変えない。写しは道具の中だけで、取り出しの組には入れない（残すだけ。次の動作には使わない）。乱数なし。
回数の重みも多数決も置かない。観測していない種類は「未観測」と書くだけで、推し量らない。
やり取り = 既存の節（560〜573）で使った返事 15 通り。場面ごとに、最後の返事 1 つだけを写しに残す（前置きの返事や比べる列・流し直しは数えない）。
返事を合わせる前の見比べは す＋せ（570 節で決めた対照）。履歴で抑える列は使わない（履歴なし）。
1 件に残す物（人の手で選んだ欄）:
  直前の形 ／ 行った事（選んだ解き方・行き先・聞いた点の名・促した者）／ 返事の結果（563 節の 5 つの語のまま）
  聞いた行の前後（足りない欄の名・照らしの種類と結果と点の語）／ 足された行 ／ 印の前後 ／ 見比べの語 ／ 宛先が合わない
残さない物: 品・先・日の値、返事の文、口の答え。口の答えの前後は「診断用（残さない）」に分けて書く。
「読めなかった」は相手の失敗と数えない（こちらの読みの側の結果として、語のまま残す）。否定は、別の行が足された事として前後に出る。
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
import kotoyui_ask_trouble_asked_run as H  # noqa: E402

A, K, R, S = H.A, H.K, H.R, H.S
VERSION = "確認の結末を残す観測 v0"
FIT = "す＋せ"
MODE = "履歴なし"
KINDS = ("埋まった", "否定", "知らない", "読めなかった", "その他")
Q = ("問い", H.Q18, H.V18)
UNKNOWN = ("返事", "覚えていない", "元の行")
NEG = ("返事", "消しゴムは入れていないよ", "別の行・補う")


def _one(reply, way="元の行", before=(), recs=(H.REC18,)):
    steps = [Q]
    for b in before:
        steps += [b, Q]
    return dict(記録=list(recs), 手順=steps + [("返事", reply, way), Q])


def _second(reply):
    it, _ = A.scene(*K.SECOND)
    q = ("問い", it["問いの文"], it["値"])
    return dict(記録=list(it["場面の文"]), 手順=[q, ("返事", reply, "元の行"), q])


SCENES = {
    "01 肯定・物だけ": _one("消しゴムを入れたよ"),
    "02 肯定・全部を述べる": _one("18日、消しゴムを鞄に入れたよ"),
    "03 肯定・別の日を述べる": _one("20日、消しゴムを鞄に入れたよ"),
    "04 肯定・別の品": _one("鉛筆を入れたよ"),
    "05 知らないの後の肯定": _one("消しゴムを入れたよ", before=(UNKNOWN,)),
    "06 知らないの後の、前置きの付いた肯定": _one("思い出した、消しゴムを入れたよ", before=(UNKNOWN,)),
    "07 否定の後の別の品の肯定": _one("鉛筆を入れたよ", before=(NEG,)),
    "08 2 件目・同じ品の肯定": _second(K.SECOND_REPLIES["同じ物"]),
    "09 2 件目・別の品の肯定": _second(K.SECOND_REPLIES["別の物"]),
    "10 否定・物だけ": _one(NEG[1], "別の行・補う"),
    "11 否定・全部を述べる": _one("18日、消しゴムは鞄に入れていないよ", "別の行・補う"),
    "12 否定・別の日を述べる": _one("20日、消しゴムは鞄に入れていないよ", "別の行・補う"),
    "13 知らない・1 行": _one(UNKNOWN[1]),
    "14 知らない・2 行": _one(UNKNOWN[1], recs=(H.REC18, H.REC20)),
    "15 短い返事": _one("消しゴムだよ"),
}


def key_of(scene):
    """重ねて数えない為の印: 記録・それまでの手順・返事の文。"""
    return json.dumps([scene["記録"], [list(map(str, s)) for s in scene["手順"][:-1]]], ensure_ascii=False)


def row_no(x):
    return int(str(x).split("-")[-1])


def row_sig(step, n):
    """1 つの行の様子。値は入れない（欄の名と、照らしの語だけ）。"""
    t = next((r for r in step["表の行"] if row_no(r["行"]) == n), None)
    c = next((r for r in step["照らした行の細目"] if row_no(r["行"]) == n), None)
    if t is None and c is None:
        return None
    return dict(足りない=None if t is None else list(t.get("足りない") or []), 照らした=c is not None,
                種類=None if c is None else c["種類"], 結果=None if c is None else c["結果"], 点=None if c is None else dict(c["点"]))


def n_rows(step):
    return max([row_no(r["行"]) for r in step["表の行"]] + [row_no(r["行"]) for r in step["照らした行の細目"]] + [0])


def record(played):
    """場面の最後の返事 1 つから、残す物と、診断用（残さない）を作る。"""
    steps = played["手順"]
    i = max(j for j, s in enumerate(steps) if s["種類"] == "返事")
    before, rep, after = steps[i - 1], steps[i], steps[i + 1]
    if rep["宛先"] is None:
        return dict(残す物=dict(形=list(before["形"]), 行った事=dict(選んだ解き方=before["選んだ解き方"], 行き先=before["行き先"], 聞いた点=None, 促した者=None),
                              返事の結果=None, 受けられなかった=True, 選べない=rep["選べない"]), 診断用=dict(口の答え=[before["口の答え"], after["口の答え"]]))
    n, p = rep["宛先"]
    nb, na = n_rows(before), n_rows(after)
    e = rep["履歴に書いた"]
    keep = dict(形=list(before["形"]),
                行った事=dict(選んだ解き方=before["選んだ解き方"], 行き先=before["行き先"], 聞いた点=p, 促した者=e["促した者"]),
                返事の結果=rep["返事の結果"],
                聞いた行=dict(前=row_sig(before, n), 後=row_sig(after, n)),
                足された行=[row_sig(after, k) for k in range(nb + 1, na + 1)],
                行の数=[nb, na], 印=[before["印"], after["印"]],
                見比べ=rep["見比べ"], 宛先が合わない=e.get("宛先が合わない"), 受けられなかった=False)
    return dict(残す物=keep, 診断用=dict(口の答え=[before["口の答え"], after["口の答え"]], 後の形=list(after["形"]), 後の選んだ解き方=after["選んだ解き方"], 後に聞く行の数=len(after["こちらから聞く行"])))


def ending(keep):
    """結末の見方（返事の結果の語を除いた、行と印の前後）。"""
    return json.dumps([keep.get("聞いた行"), keep.get("足された行"), keep.get("印"), keep.get("宛先が合わない")], ensure_ascii=False, sort_keys=True, default=str)


def carried(keep, scene):
    """残す物の中に、問いの品や先の語が入っていないか。"""
    words = {str(v) for s in scene["手順"] if s[0] == "問い" for v in s[2][:2] if isinstance(v, str)}
    text = json.dumps(keep, ensure_ascii=False, default=str)
    return sorted(w for w in words if w in text)


def tally(log):
    by = {k: [n for n, r in log.items() if r["残す物"]["返事の結果"] == k] for k in KINDS}
    ends, shapes = {}, {}
    for n, r in log.items():
        ends.setdefault(ending(r["残す物"]), []).append(n)
        shapes.setdefault(json.dumps(r["残す物"]["形"], ensure_ascii=False), []).append(n)
    res = lambda n: log[n]["残す物"]["返事の結果"]  # noqa: E731
    return dict(件数=len(log), 結果ごと=by, 未観測の種類=[k for k in KINDS if not by[k]], 受けられなかった=[n for n, r in log.items() if r["残す物"]["受けられなかった"]],
                結末の種類の数=len(ends), 結末ごと=[dict(場面=v, 結果=sorted({str(res(n)) for n in v})) for v in ends.values()],
                前後が同じで結果の語だけが違う組=[v for v in ends.values() if len({res(n) for n in v}) > 1],
                埋まったの中の結末の種類の数=len({ending(log[n]["残す物"]) for n in by["埋まった"]}),
                形の種類の数=len(shapes), 形ごとの結果=[dict(形=json.loads(s), 場面=v, 結果=sorted({str(res(n)) for n in v})) for s, v in shapes.items()],
                同じ形で結果が割れた形の数=sum(1 for v in shapes.values() if len({res(n) for n in v}) > 1),
                促した者=sorted({str(r["残す物"]["行った事"]["促した者"]) for r in log.values()}),
                品や先の語を持ち越した場面=[n for n, r in log.items() if r["持ち越した語"]])


def memory_of(parse, out):
    base = R.safe(lambda: A.run(parse, S.SETS[K.START]))
    if "数え" not in base or base["数え"].get("止まった"):
        out["止まった"]["始まり"] = base.get("止まった") or base.get("数え", {}).get("止まった")
        return None
    memory = {n: dict(形=d["形"], how=d["解き方"]) for n, d in base["経験"].items()}
    ep = R.safe(lambda: K.episode(parse, K.ARMS["① 埋まる"], memory))
    if not ep.get("残したか"):
        out["止まった"]["残す経験"] = ep.get("止まった") or "①で残らなかった"
        return None
    memory[K.KEPT_NAME] = dict(形=ep["残した物"]["形"], how=A.ASKING)
    return memory


def collect(parse, memory, out=None):
    keys, log, plays = {}, {}, {}
    for name, scene in SCENES.items():
        k = key_of(scene) + scene["手順"][-2][1]
        if k in keys:
            if out is not None:
                out["重ねて数えなかった"].append([name, keys[k]])
            continue
        keys[k] = name
        r = R.safe(lambda scene=scene: H.play(parse, name, scene, memory, H.MODES[MODE], FIT))
        if "手順" not in r:
            if out is not None:
                out["止まった"][name] = r.get("止まった")
            continue
        rec = record(r)
        rec["持ち越した語"] = carried(rec["残す物"], scene)
        log[name], plays[name] = rec, r
    return log, plays


def run(parse):
    out = dict(版=VERSION, 見比べ=FIT, 列=MODE, 止まった={}, 重ねて数えなかった=[], 経験の組=None, 写し={}, 数え={})
    memory = memory_of(parse, out)
    if memory is None:
        return out
    out["経験の組"] = {n: m["how"] for n, m in memory.items()}
    log, plays = collect(parse, memory, out)
    out["写し"] = log
    out["数え"] = tally(log)
    # 写しを作った後に同じ場面をもう一度流す。写しは取り出しの組に入れていないので、同じに成る筈（作りで決まる分。重ねて数えない）
    _, again = collect(parse, memory)
    out["数え"]["写しの前後で既存の問いの結果が違う場面"] = [n for n in plays if n not in again or plays[n]["問いごと"] != again[n]["問いごと"]]
    out["手順"] = {n: dict(問いごと=p["問いごと"], 返事ごと=p["返事ごと"], 履歴=p["履歴"], 記録の解析=p["記録の解析"], 手順=p["手順"]) for n, p in plays.items()}
    return out


def lines_of(out):
    rows = [dict(止まった=out["止まった"], 経験の組=out["経験の組"], 重ねて数えなかった=out["重ねて数えなかった"])]
    if not out["数え"]:
        return rows
    rows.append(dict(数え=out["数え"]))
    for n, r in out["写し"].items():
        rows.append(dict(場面=n, 残す物=r["残す物"], 診断用=r["診断用"]))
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
