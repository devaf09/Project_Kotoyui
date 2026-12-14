"""所在の記録を、薄れで読むか、時点で読むか（研究担当 #1022 の (a)、測る側の claude、開発用の比較）。

  python tools/kotoyui_decay_or_time_run.py --out 出力.json [--words 語.json]

責任者の案（12/15、研究担当の持ち主メモ経由）「時間の波で情報を時点ごとに使い分けられるなら、経過時間だけで薄める範囲を限定する」。
採点の前提（研究担当の物）: 同じ物について、1 日目は入れ物A、2 日目に鞄へ移し、その後は移動なし。両日の所在を明示した確定記録だけを渡す。
問いは 3 つを別々に: 現在（鞄）、1 日目（入れ物A）、2 日目（鞄）。
報告の順: 正順（1 日目の記録を先に報告）と逆順（出来事の日はそのまま、2 日目の記録を先に報告）。
比べる 4 つ（解析は使わない。日時つきの記録を直接渡し、順位と強さだけを見る）:
  元       11 月の土台の関係の表（i49e_relation.Relation、半減 1,024）。報告ごとに時間を 1 つ進める。問いの時点は読めない。
  減衰なし 同じ表で薄れを外す（半減を無限に）。
  時点・出来事の日  刻みの波（i49zzzzz_time_clock.Line、速い 15 本）に、物×場所×出来事の日 を足し、問いの日で読む。薄れは無い。
  時点・報告の日    同じ波に、報告の日（報告の順）だけを渡す診断。出来事の日が取れない時の姿。
「現在」は 3 日目に問う。経過が延びた時の姿を見る為に、現在を 5・10・30 日目に置いた読みも別に残す。
表の 2 つ（元・減衰なし）は、1 位と 2 位が同点なら「保留（競合）」と数える（表そのものは候補の並びで先の物を答える）。
時点不明の扱い: 1 位と 2 位の差が、記録が 1 つも無い場所の強さ（雑音の大きさ）以下なら「保留」とする。
v0.2（研究担当 #1026 の (ii)）: 2 つ目の例「二」を足す。1 日目は入れ物A、6 日目に鞄へ移す（移動はこの 1 回）。
  問いは 0 日目（記録より前。期待は不明）・4 日目（入れ物A）・6 日目（鞄、移動の直後）・10 日目（鞄）。
  採点側の対照「時点順」: 問いの日までの記録のうち、出来事の日が一番遅い物（無ければ不明）。道具の答えには混ぜない。
  観測「向き」: 刻みの波の重なりの虚部（位相のずれの sin の平均）の符号を、場所ごとに残す。
  記録が問いの日より前か後かを表す既存の手掛かりに成るかを見るだけで、点数には使わない（新しい重みは置かない）。
  1 つ目の例「一」は v0.1 と同じ（出力も同じ欄に、対照と向きを足しただけ）。
v0.3（研究担当 #1032）: 3 つ目の例「三」を足す。1 日目は入れ物A、6 日目に鞄へ移し、12 日目に入れ物A へ戻す。
  問いは 0・4・6・10・12・30 日目（期待は 不明・入れ物A・鞄・鞄・入れ物A・入れ物A）。入れ物A の根拠の日は 4 日目なら 1、12 日目以降なら 12。
  刻みの波の読み（近さ）は、どの記録を根拠にしたかを出さないので、根拠の日は「未測定」と書く（v0.2 までは問いの日を書いていた。誤解を招く為に直す）。
  採点側の対照「時点順」は、問いの日より後の記録を除いて出来事の日が一番遅い物を取る単純な基準。読み分けの条件の確かめで、波の成績には数えない。
v0.4（研究担当 #1035 の (1)）: 刻みの波の読みに「寄与」を足す。記録 1 つずつだけを入れた波で同じ式の実部を読み、
  場所ごとの合算と、全部の記録を入れた時の点との差を残す（読み方も答えも変えない。最大の寄与を根拠とは断定しない）。
  例三に報告の順「混ぜ順」（6 日目・1 日目・12 日目の順に報告）を足す。
手で置いた値: 刻みの波は 323 節の「速い」（素数 2〜47 の 15 本、D 2048）。報告ごとに 1 日進める事。保留の線（記録の無い場所の強さの絶対値の最大）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "intervention"))
import i49e_relation as R  # noqa: E402
import i49zzzzz_time_clock as C  # noqa: E402
import numpy as np  # noqa: E402

VERSION = "時点で読むか薄れで読むか v0.4"
WORD = "中"
NOISE = "（記録の無い場所）"


MOVE_DAY = dict(一=2, 二=6, 三=6)
BACK_DAY = dict(三=12)


def records(names, order, case="一"):
    """→ [(物, 場所, 出来事の日, 報告の日)]。報告の日 = 報告の順（1 から）。"""
    item, a, b = names["物"], names["入れ物A"], names["鞄"]
    ev = [(item, a, 1), (item, b, MOVE_DAY[case])]
    if case in BACK_DAY:
        ev.append((item, a, BACK_DAY[case]))
    if order == "逆順":
        ev = ev[::-1]
    elif order == "混ぜ順":
        ev = [ev[1], ev[0]] + ev[2:]
    return [(i, p, d, k) for k, (i, p, d) in enumerate(ev, 1)]


def table_read(recs, half, places, item):
    rel = R.Relation(lambda w: None, half=half)
    for k, (i, p, _, _) in enumerate(recs):
        if k:
            rel.tick()
        rel.learn((i, p, WORD))
    rel.tick()                                           # 問う日（報告の最後の翌日）
    out = rel.ask(1, (item, None, WORD), list(places))
    pts = {c: round(float(out["点"].get(c, 0.0)), 6) for c in places}
    top = sorted(pts.values(), reverse=True)
    tie = len(top) > 1 and top[0] == top[1]
    return dict(段=out["段"], 点=pts, 表の答え=out["答え"], 同点=tie, 答え=None if tie else out["答え"])


def wave_read(recs, use, places, item, day):
    m = C.Line(kind="速い")
    for i, p, d, k in recs:
        m.put(i, p, d if use == "出来事の日" else k)
    if NOISE not in m.places:
        m.places.append(NOISE)
    s = dict(m.read(item, day))
    pts = {c: s[c] for c in places}
    rank = sorted(places, key=lambda c: -pts[c])
    gap = round(pts[rank[0]] - pts[rank[1]], 4)
    floor = abs(s[NOISE])
    w = m.waves.get(m._k(day))
    key = C.sym(item, m.d) * m._c(day)
    turn = {c: round(float(np.imag(np.vdot(key * C.sym(c, m.d), w))) / m.d, 4) for c in places}
    parts = []
    for i, p, d, k in recs:
        one = C.Line(kind="速い")
        t = d if use == "出来事の日" else k
        one.put(i, p, t)
        w1 = one.waves.get(one._k(day))
        v = {c: round(float(np.real(np.vdot(key * C.sym(c, m.d), w1))) / m.d, 6) for c in places}
        parts.append(dict(場所=p, 日=t, 前後="前" if t < day else ("同じ日" if t == day else "後"), 読み=v))
    full = {c: float(np.real(np.vdot(key * C.sym(c, m.d), w))) / m.d for c in places}
    total = {c: round(sum(x["読み"][c] for x in parts), 6) for c in places}
    own = {c: round(sum(x["読み"][c] for x in parts if x["場所"] == c), 6) for c in places}
    return dict(点=pts, 雑音=s[NOISE], 差=gap, 答え=rank[0] if gap > floor else None, 向き=turn,
                寄与=dict(記録ごと=parts, 同じ場所の合算=own, 全寄与の合計=total,
                          全部の時との差={c: round(full[c] - total[c], 6) for c in places}))


def last_before(recs, day):
    """採点側の対照: 問いの日までの記録のうち、出来事の日が一番遅い物の場所（無ければ None）。"""
    past = [(d, p) for _, p, d, _ in recs if d <= day]
    return max(past)[1] if past else None


def questions(names, case):
    if case == "一":
        return dict(現在=(3, names["鞄"]), 一日目=(1, names["入れ物A"]), 二日目=(2, names["鞄"]))
    qs = {"0日目": (0, None), "4日目": (4, names["入れ物A"]), "6日目": (6, names["鞄"]), "10日目": (10, names["鞄"])}
    if case == "三":
        qs.update({"12日目": (12, names["入れ物A"]), "30日目": (30, names["入れ物A"])})
    return qs


def run(names, case="一"):
    places = [names["入れ物A"], names["鞄"]]
    qs = questions(names, case)
    res = dict(版=VERSION, 例=case, 刻みの波=C.VERSION, 速さ="速い", D=C.D, 問い={k: dict(日=v[0], 期待=v[1]) for k, v in qs.items()}, 順={})
    for order in ("正順", "逆順") + (("混ぜ順",) if case == "三" else ()):
        recs = records(names, order, case)
        o = dict(記録=[dict(物=i, 場所=p, 出来事の日=d, 報告の日=k) for i, p, d, k in recs], 方式={})
        for meth, half in (("元", 1024.0), ("減衰なし", float("inf"))):
            r = table_read(recs, half, places, names["物"])
            o["方式"][meth] = {q: dict(r, 当たり=r["答え"] == want, 根拠の日="読まない") for q, (_, want) in qs.items()}
        for use in ("出来事の日", "報告の日"):
            o["方式"]["時点・" + use] = {}
            for q, (day, want) in qs.items():
                r = wave_read(recs, use, places, names["物"], day)
                o["方式"]["時点・" + use][q] = dict(r, 当たり=r["答え"] == want, 保留=r["答え"] is None, 根拠の日="未測定")
            if case == "一":
                o["方式"]["時点・" + use]["現在が遠い時"] = {str(d): wave_read(recs, use, places, names["物"], d) for d in (5, 10, 30)}
        o["方式"]["対照・時点順"] = {q: dict(答え=last_before(recs, day), 当たり=last_before(recs, day) == want, 根拠の日=max([d for _, _, d, _ in recs if d <= day], default=None))
                                  for q, (day, want) in qs.items()}
        res["順"][order] = o
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="{物, 入れ物A, 鞄} の実際の語（無ければ記号のまま）")
    a = ap.parse_args()
    names = dict(物="物A", 入れ物A="入れ物A", 鞄="鞄")
    if a.words:
        with open(a.words, encoding="utf-8") as f:
            names.update(json.load(f))
    res = dict(一=run(names, "一"), 二=run(names, "二"), 三=run(names, "三"))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    sha = hashlib.sha256(open(a.out, "rb").read()).hexdigest()[:12]
    lab = {names["入れ物A"]: "入れ物A", names["鞄"]: "鞄", None: "保留"}
    o = sys.stdout.buffer
    o.write(("%s / 出力 sha256 %s\n" % (VERSION, sha)).encode("utf-8"))
    for case, rc in res.items():
      for order, r in rc["順"].items():
        for meth, qs in r["方式"].items():
            row = []
            for q in rc["問い"]:
                x = qs[q]
                pts = ", ".join("%s %s" % (lab[c], v) for c, v in x["点"].items()) if "点" in x else "根拠の日 %s" % x["根拠の日"]
                turn = (" 向き " + ", ".join("%s %s" % (lab[c], v) for c, v in x["向き"].items())) if "向き" in x else ""
                row.append("%s→%s%s（%s%s）" % (q, lab[x["答え"]], "○" if x["当たり"] else "×", pts, turn))
            far = ""
            if "現在が遠い時" in qs:
                far = " / 遠い現在 " + ", ".join("%s日→%s（差 %s）" % (d, lab[v["答え"]], v["差"]) for d, v in qs["現在が遠い時"].items())
            o.write(("例%s・%s・%s: %s%s\n" % (case, order, meth, " / ".join(row), far)).encode("utf-8"))

    for order in ("正順", "混ぜ順"):
        m = res["三"]["順"][order]["方式"]["時点・出来事の日"]
        for q, x in m.items():
            z = x["寄与"]
            parts = "; ".join("%s %s日(%s) 入れ物A %s 鞄 %s" % (lab[p["場所"]], p["日"], p["前後"], p["読み"][names["入れ物A"]], p["読み"][names["鞄"]]) for p in z["記録ごと"])
            o.write(("寄与 例三・%s・%s: %s / 合算 %s / 全部との差 %s\n" % (order, q, parts,
                     {lab[c]: v for c, v in z["同じ場所の合算"].items()}, {lab[c]: v for c, v in z["全部の時との差"].items()})).encode("utf-8"))


if __name__ == "__main__":
    main()
