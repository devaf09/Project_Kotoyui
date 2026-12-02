"""I49zzzzz 段 8 の下調べ: 初回に読み落とした一言を一度だけ読み直す価値（研究担当の指定 = 掲示板 #152。小さい作り物だけ。未確定の試し）。

読み方は日誌読み（`i49zzzzz_demo_log` の keys・memory・points、物と動作と組の和）。読んだ範囲の発話ごとに点を足し、点差の符号で作業を決める（0 = 保留）。
初回はどの方式も同じ短い範囲（最後の一言だけ）で読み、その状態を写してから各方式を始める。
  ① 直ちに答える: 初回のまま。
  ② 同じ一言をもう一度読む: 範囲 = 最後の一言 × 2。新しい情報は無い（点差だけが膨らむかを見る）。
  ③ 自分で選ぶ: 初回に読まなかった発話の内、一番近い 1 つ（問いの発話は除く）を足して読む。選ぶ所に正解・手掛かりの位置は渡さない。
  ③' 参照: 資料の作成者が指定した手掛かりの発話を足して読む（有用な箇所を正しく渡した参照条件。③ と分けて数える）。
作り物の 3 種類（どれも、2 つの作業の問いが開いたまま、最後に一言の返事）:
  反転: 最後の一言は両方の作業に同じだけ出る物だけ（初回は保留）。手掛かりの一言だけが違う 2 版で、正解が 甲・乙 に替わる。
  十分: 最後の一言だけで正解が決まる。手掛かりの位置には、正解の側を支える一言 / もう片方の作業の物を言う古い一言 のどちらか。
  無い: 最後の一言は保留。履歴には、どちらの日誌にも無い物の一言しか無い。
手掛かりの位置は、最後の一言の 1・2・3 つ前（間は関係の無い一言で埋める）。
手で置いた物: 作り物の語・日誌、③ の選び方（一番近い未読の発話、問いは除く）、読む数は 1 つだけ、点の足し方（発話ごとの和）。乱数は使わない。
"""
from __future__ import annotations

import i49zzzzz_demo_log as D
import i49zzzzz_task_reference as R

KIND = D.SUM
METHODS = ("① 直ちに答える", "② 同じ一言をもう一度読む", "③ 未読の一番近い発話を 1 つ足す", "③' 参照: 作成者が指定した発話を足す")
TASKS = ("棚", "窓")


def _np(noun, verb):
    return [(1, noun, "NOUN", 3, "obj", noun), (2, "を", "ADP", 1, "case", "を"), (3, verb, "VERB", 0, "ROOT", verb)]


def _ask(task):
    return [(1, task, "NOUN", 3, "nsubj", task), (2, "は", "ADP", 1, "case", "は"), (3, "？", "PUNCT", 1, "punct", "？")]


def diaries():
    """作業 2 つの日誌。甲 = 板・磨く、乙 = 布・磨く。箱 は両方に 1 回ずつ（どちらにも同じだけ効く）。"""
    return D.memory([{"作業": TASKS[0], "語の並びたち": [_np("板", "磨く"), _np("箱", "運ぶ")]}, {"作業": TASKS[1], "語の並びたち": [_np("布", "磨く"), _np("箱", "運ぶ")]}])


def world():
    """→ [dict(ID, 種類, 発話=[(話者, 役割, 語の並び)], 候補, 正解, 手掛かりの位置（後ろから、無ければ None）)]。役割 = 問い / 発話。"""
    out = []
    filler = _np("天気", "話す")
    for pos in (1, 2, 3):
        for side, clue in ((0, "板"), (1, "布")):
            out.append(dict(種類="反転", 正解=TASKS[side], 最後=_np("箱", "運ぶ"), 手掛かり=_np(clue, "磨く"), pos=pos, ID=f"反転_{pos}_{'甲乙'[side]}"))
        out.append(dict(種類="十分", 正解=TASKS[0], 最後=_np("板", "磨く"), 手掛かり=_np("板", "運ぶ"), pos=pos, ID=f"十分・同じ側_{pos}"))
        out.append(dict(種類="十分", 正解=TASKS[0], 最後=_np("板", "磨く"), 手掛かり=_np("布", "運ぶ"), pos=pos, ID=f"十分・古い別の話_{pos}"))
        out.append(dict(種類="無い", 正解=None, 最後=_np("箱", "運ぶ"), 手掛かり=_np("鍵", "探す"), pos=pos, ID=f"無い_{pos}"))
    rows = []
    for w in out:
        hist = [("佐", "問い", _ask(TASKS[0])), ("田", "問い", _ask(TASKS[1]))]
        mid = [("鈴", "発話", filler)] * 3
        mid[3 - w["pos"]] = ("鈴", "発話", w["手掛かり"])
        us = hist + mid + [("鈴", "発話", w["最後"])]
        rows.append(dict(ID=w["ID"], 種類=w["種類"], 発話=us, 候補=list(TASKS), 正解=w["正解"], 手掛かりの番号=len(us) - 1 - w["pos"]))
    return rows


def read_span(row, mem, idx):
    """読んだ発話の番号の並び idx（重なりも数える）→ (対象 / 保留, 点差)。"""
    a, b = row["候補"]
    d = 0
    for i in idx:
        rk = D.keys(row["発話"][i][2])
        d += D.points(rk, mem, a, KIND) - D.points(rk, mem, b, KIND)
    return (a if d > 0 else (b if d < 0 else R.UNDECIDABLE)), d


def pick_unread(utts, read):
    """選ぶ所: 発話の役割と、もう読んだ番号だけを見る（正解・手掛かりの位置は渡さない）。→ 一番近い未読の発話の番号 か None。"""
    for i in range(len(utts) - 1, -1, -1):
        if i not in read and utts[i][1] != "問い":
            return i
    return None


def run(row, mem, method, ref=None):
    """→ dict(答え, 点差, 読んだ番号, 手数)。初回の状態（読んだ番号 = 最後の一言）を写して始める。"""
    first = [len(row["発話"]) - 1]
    idx = list(first)
    if method == METHODS[1]:
        idx = idx + first
    elif method == METHODS[2]:
        j = pick_unread([(u[0], u[1]) for u in row["発話"]], set(first))
        idx = idx + ([j] if j is not None else [])
    elif method == METHODS[3]:
        idx = idx + ([ref] if ref is not None else [])
    t, d = read_span(row, mem, idx)
    return dict(答え=t, 点差=d, 読んだ番号=idx, 手数=len(idx) - 1, 読んだ発話の種類=len(set(idx)))


def measure(rows=None, mem=None):
    rows, mem = rows or world(), mem or diaries()
    out = {}
    lab = lambda t, g: ("保留" if t in R.HOLDS else ("当たり" if t == g else "誤り")) if g else ("保留" if t in R.HOLDS else "断定")
    for m in METHODS:
        c = dict(救った=0, 壊した=0, 保留=0, 当たり=0, 誤り=0, 手数=0, 同じ情報で点差だけ膨らんだ=0)
        per = {}
        for r in rows:
            r0 = run(r, mem, METHODS[0])
            r1 = run(r, mem, m, ref=r["手掛かりの番号"])
            a0, a1 = lab(r0["答え"], r["正解"]), lab(r1["答え"], r["正解"])
            c["救った"] += a0 != "当たり" and a1 == "当たり"
            c["壊した"] += a0 == "当たり" and a1 != "当たり"
            c["保留"] += a1 == "保留"
            c["当たり"] += a1 == "当たり"
            c["誤り"] += a1 == "誤り"
            c["手数"] += r1["手数"]
            c["同じ情報で点差だけ膨らんだ"] += r1["答え"] == r0["答え"] and abs(r1["点差"]) > abs(r0["点差"]) and r1["読んだ発話の種類"] == r0["読んだ発話の種類"]
            per[r["ID"]] = dict(前=a0, 後=a1, 点差=[r0["点差"], r1["点差"]], 読んだ位置=[len(r["発話"]) - 1 - i for i in r1["読んだ番号"]])
        kinds = sorted({r["種類"] for r in rows})
        c["種類ごとの当たり"] = {k: f"{sum(per[r['ID']]['後'] == '当たり' for r in rows if r['種類'] == k)} / {sum(r['種類'] == k for r in rows)}" for k in kinds}
        c["種類ごとの保留"] = {k: sum(per[r["ID"]]["後"] == "保留" for r in rows if r["種類"] == k) for k in kinds}
        out[m] = dict(数=c, 行ごと=per)
    return out



# ---- 段 8 の開発比べ（研究担当の指定 = 掲示板 #154）: 中身で読む所を選ぶ。根拠は発話ごとに一度だけ数える ----
METHODS2 = ("① 直ちに答える", "② 同じ一言を再読（発話ごとに一度だけ数える）", "③ 最近の未読を足す", "④ 中身で選ぶ（日誌の点差の絶対値が一意に最大で正）", "③' 参照: 要る発話を足す")


def task_points(row, mem, idx):
    """読んだ発話の番号の並び idx → 発話の番号ごとに一度だけ数えた (作業点 {作業: 点}, 点差, 答え)。"""
    a, b = row["候補"]
    pts = {a: 0, b: 0}
    for i in sorted(set(idx)):
        rk = D.keys(row["発話"][i][2])
        for c in (a, b):
            pts[c] += D.points(rk, mem, c, KIND)
    d = pts[a] - pts[b]
    return pts, d, (a if d > 0 else (b if d < 0 else R.UNDECIDABLE))


def pick_by_content(row, mem, read):
    """選ぶ所（#154 の一つだけ）: 未読の発話（問いは除く）ごとに |候補甲の点 − 候補乙の点| を出し、一意に最大で正ならその番号。→ (番号 か None, 調べた件数)。"""
    a, b = row["候補"]
    sc = []
    for i, u in enumerate(row["発話"]):
        if i in read or u[1] == "問い":
            continue
        rk = D.keys(u[2])
        sc.append((abs(D.points(rk, mem, a, KIND) - D.points(rk, mem, b, KIND)), i))
    if not sc:
        return None, 0
    top = max(v for v, _ in sc)
    hit = [i for v, i in sc if v == top]
    return (hit[0] if top > 0 and len(hit) == 1 else None), len(sc)


def run2(row, mem, method):
    """→ dict(答え, 点差, 作業点, 読んだ番号, 足した番号, 調べた件数)。"""
    first = [len(row["発話"]) - 1]
    add, looked = None, 0
    idx = list(first)
    if method == METHODS2[1]:
        idx = idx + first
    elif method == METHODS2[2]:
        add = pick_unread([(u[0], u[1]) for u in row["発話"]], set(first))
        looked = 0 if add is None else 1
    elif method == METHODS2[3]:
        add, looked = pick_by_content(row, mem, set(first))
    elif method == METHODS2[4]:
        add = row["要る発話"]
    if add is not None:
        idx = idx + [add]
    pts, d, t = task_points(row, mem, idx)
    return dict(答え=t, 点差=d, 作業点=pts, 読んだ番号=idx, 足した番号=add, 調べた件数=looked)


def _conv(mid, last):
    hist = [("佐", "問い", _ask(TASKS[0])), ("田", "問い", _ask(TASKS[1]))]
    return hist + [("鈴", "発話", m) for m in mid] + [("鈴", "発話", last)]


def world2():
    """#154 の追加の小さい対（10 行）。要る発話 = 正解を決める一言の番号（要らなければ None）。別件 = 片側に同じだけ合うが今回の問いの根拠ではない一言（作成者の札）。
      紛らわしい別件（4）: 正しい一言と、反対側に同じ強さで合う別件の一言を両方置き、順だけを入れ替える。最後の一言は両方に同じ物。
      共通語だけ（2）: 手掛かりは 3 つ前、間の 2 つは両方の日誌に同じだけ在る語だけ。
      十分に別件が割り込む（2）: 最後の一言で甲に決まる。反対側に同じ強さで合う別件の一言が 1 つ前 / 2 つ前に在る。
      取り違えの訂正（2）: 最後の一言は片側に弱く合う（初回は誤対象）。2 つ前の一言が反対側に強く合い、それが正解。
    """
    W, F = _np("天気", "話す"), _np("箱", "運ぶ")
    clue = {TASKS[0]: _np("板", "磨く"), TASKS[1]: _np("布", "磨く")}
    weak = {TASKS[0]: _np("板", "運ぶ"), TASKS[1]: _np("布", "運ぶ")}
    rows = []
    for side in (0, 1):
        g, o = TASKS[side], TASKS[1 - side]
        for order in ("正しい一言が近い", "別件が近い"):
            mid = [W, clue[g], clue[o]] if order == "別件が近い" else [W, clue[o], clue[g]]
            us = _conv(mid, F)
            k = 3 if order == "別件が近い" else 4
            rows.append(dict(ID=f"紛らわしい別件_{order}_{'甲乙'[side]}", 種類="紛らわしい別件", 発話=us, 候補=list(TASKS), 正解=g, 要る発話=k))
    for side in (0, 1):
        g = TASKS[side]
        us = _conv([clue[g], F, F], F)
        rows.append(dict(ID=f"共通語だけ_{'甲乙'[side]}", 種類="共通語だけ", 発話=us, 候補=list(TASKS), 正解=g, 要る発話=2))
    for pos in (1, 2):
        mid = [W, W, W]
        mid[3 - pos] = clue[TASKS[1]]
        us = _conv(mid, clue[TASKS[0]])
        rows.append(dict(ID=f"十分に別件が割り込む_{pos}", 種類="十分に別件が割り込む", 発話=us, 候補=list(TASKS), 正解=TASKS[0], 要る発話=None))
    for side in (0, 1):
        g, o = TASKS[side], TASKS[1 - side]
        us = _conv([W, clue[g], W], weak[o])
        rows.append(dict(ID=f"取り違えの訂正_{'甲乙'[side]}", 種類="取り違えの訂正", 発話=us, 候補=list(TASKS), 正解=g, 要る発話=3))
    return rows


def world_wiring():
    """元の 15 行（配線確かめ用）。要る発話 = 反転は手掛かりの番号、十分・無い は None。"""
    return [dict(r, 要る発話=(r["手掛かりの番号"] if r["種類"] == "反転" else None)) for r in world()]


def measure2(rows=None, mem=None):
    rows, mem = rows if rows is not None else world2(), mem or diaries()
    lab = lambda t, g: "保留" if t in R.HOLDS else (("当たり" if t == g else "誤対象") if g else "断定")
    out = {}
    for m in METHODS2:
        c = {k: 0 for k in ("正しい発話を選べた", "保留→正解", "誤対象→正解", "保留→誤対象", "正解→誤対象", "正解→保留", "不要な追加", "差だけ膨らんだ", "読んで足した件数", "選ぶために調べた件数", "当たり", "保留", "誤対象")}
        per = {}
        for r in rows:
            r0, r1 = run2(r, mem, METHODS2[0]), run2(r, mem, m)
            a0, a1 = lab(r0["答え"], r["正解"]), lab(r1["答え"], r["正解"])
            c["正しい発話を選べた"] += r1["足した番号"] == r["要る発話"]
            c["保留→正解"] += a0 == "保留" and a1 == "当たり"
            c["誤対象→正解"] += a0 == "誤対象" and a1 == "当たり"
            c["保留→誤対象"] += a0 == "保留" and a1 == "誤対象"
            c["正解→誤対象"] += a0 == "当たり" and a1 == "誤対象"
            c["正解→保留"] += a0 == "当たり" and a1 == "保留"
            c["不要な追加"] += r["要る発話"] is None and r1["足した番号"] is not None
            c["差だけ膨らんだ"] += r1["答え"] == r0["答え"] and abs(r1["点差"]) > abs(r0["点差"])
            c["読んで足した件数"] += r1["足した番号"] is not None
            c["選ぶために調べた件数"] += r1["調べた件数"]
            c[a1 if a1 in ("当たり", "保留", "誤対象") else "保留"] += a1 != "断定"
            n = len(r["発話"]) - 1
            per[r["ID"]] = dict(前=a0, 後=a1, 点差=[r0["点差"], r1["点差"]], 作業点=r1["作業点"], 足した位置=(None if r1["足した番号"] is None else n - r1["足した番号"]),
                                参照の位置=(None if r["要る発話"] is None else n - r["要る発話"]))
        out[m] = dict(数=c, 行ごと=per)
    return out

if __name__ == "__main__":
    import json
    res = measure()
    print(json.dumps({m: v["数"] for m, v in res.items()}, ensure_ascii=False, indent=1))
