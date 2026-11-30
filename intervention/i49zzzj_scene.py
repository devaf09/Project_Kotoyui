"""I49zzzj: 場面を保つ表現の比べ。人物・場所・物・目標を別々の席で持つと、場面に合う続きを選べるか（未確定の試し。数えだけ）。

研究担当（掲示板の gpt）の案を、道具にした物。84 節で「話のまとまりが、ほぼ人でしか見えない」と分かった事の続き。
席の中身は、表に人が付けたラベルをそのまま使う（上限を見るための試し。ラベルは手で置いた物）。文は読まない。

表（タブ区切り、UTF-8、1 行目は列の名前）:
  問 / 条件 / 役 / 行 / 人物 / 場所 / 物 / 目標 / 切れ目 / 正解 / 文
  役は 履歴・候補A・候補B。分からない席は「-」（その行ではその席を足さない）。
  切れ目は履歴の行だけ（その行から場面が替わるなら 1）。正解は候補の行だけ（続きとして正しい方に 1）。
  切れ目と正解と条件は、採点だけに使う。読み方には渡さない。

読み方（履歴から、候補 A と B のどちらが続きかを選ぶ。点が同じなら「同点」と数え、半分の当たりにする）:
  前の行だけ        直前の行と同じ値の席の割合
  席ごとの最新の値  席ごとに、分かっている一番新しい値と同じ席の割合（数えない。半減期に依らない）
  目標の下に物      最新の値と同じ。ただし物の席は、今の目標が続いている行（履歴の後ろから、目標が同じ間）の中の値だけを見る。
                    目標が替わった後、まだ物が出ていなければ、物の席は使わない（前の場面の物を残さない。89 節の読みから）
  手掛かりで束を引く  履歴の最後の行で分かっている席を手掛かりにして、分からない席は「手掛かりの席が全部同じ、一番新しい前の行」の値で埋める。
                    行を席の束（組）として持ち、一部から残りを呼び戻す形。どの席がどの席の下か、は置かない。合う行が無い席は使わない（run89 の読みから）
  人物だけ          人物の席の、薄めた数えの割合
  役割別の数え      4 つの席それぞれの、薄めた数えの割合の平均
  〜を除く          役割別の数えから、席を 1 つ除いた物（4 通り）
  組の数え          2 つの席の値の組（6 通り）の、薄めた数えの割合の平均
  役割別と組        上の 2 つの平均
薄め方: 履歴の最後の行を 1 として、1 行さかのぼるごとに 0.5 ** (1 / HALF) を掛ける。
席は、候補 A と B の両方で分かっている物だけを使う（片方だけ情報が多い候補が、得も損もしないように）。

切れ目: 履歴の 2 行目から後の各行で、その行を足す前の「合わなさ」（1 − 点）を出し、切れ目の行で大きいかを AUC で見る。
  全部の行（1 行目は除く）での数と、検査の行（probe 行目、初めは 3。0 なら履歴の最後の行）だけでの数を、分母と一緒に出す。

手で置く物: 物の席を目標の下に付けるという形（「目標の下に物」だけ）、半減期 HALF（4 行。run77 に合わせた）、席の重みを等しくする事、組を 2 つの席までにする事。
"""
from __future__ import annotations

import csv
from itertools import combinations

import numpy as np

ROLES = ("人物", "場所", "物", "目標")
PAIRS = tuple(combinations(ROLES, 2))
HALF = 4.0
NONE = "-"
COLS = ("問", "条件", "役", "行", "人物", "場所", "物", "目標", "切れ目", "正解", "文")
NAMES = ("前の行だけ", "席ごとの最新の値", "目標の下に物", "手掛かりで束を引く", "人物だけ", "役割別の数え") + tuple(r + "を除く" for r in ROLES) + ("組の数え", "役割別と組")


def read_items(path):
    """表 → 問いの list。問いは dict(問, 条件, 履歴 [行…], 候補 {A, B}, 正解 "A" か "B")。"""
    qs = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            q = qs.setdefault(row["問"], dict(問=row["問"], 条件=row["条件"], 履歴=[], 候補={}, 正解=None))
            line = {r: (row.get(r) or NONE).strip() for r in ROLES}
            line["文"] = (row.get("文") or "").strip()            # 読み方には使わない（文を読む道具 i49zzzk が使う）
            if row["役"] == "履歴":
                line["切れ目"] = row.get("切れ目", NONE).strip() == "1"
                q["履歴"].append((int(row["行"]), line))
            else:
                k = row["役"][-1]
                q["候補"][k] = line
                if row.get("正解", "").strip() == "1":
                    q["正解"] = k
    out = []
    for q in qs.values():
        q["履歴"] = [ln for _, ln in sorted(q["履歴"], key=lambda x: x[0])]
        if set(q["候補"]) != {"A", "B"} or q["正解"] is None or not q["履歴"]:
            raise ValueError(f"問 {q['問']}: 履歴・候補A・候補B・正解がそろっていない")
        out.append(q)
    return out


def write_items(path, qs):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(COLS)
        for q in qs:
            for i, ln in enumerate(q["履歴"], 1):
                w.writerow([q["問"], q["条件"], "履歴", i] + [ln.get(r, NONE) for r in ROLES] + [int(bool(ln.get("切れ目"))), NONE, ln.get("文", "")])
            for k in ("A", "B"):
                c = q["候補"][k]
                w.writerow([q["問"], q["条件"], "候補" + k, 0] + [c.get(r, NONE) for r in ROLES] + [NONE, int(q["正解"] == k), c.get("文", "")])


def weights(n, half=HALF):
    return 0.5 ** ((n - 1 - np.arange(n)) / float(half))


def share(hist, key, value, half=HALF):
    """履歴の中で key（席、または席の組）が value だった行の、薄めた数えの割合。分かっている行が無ければ None。"""
    w = weights(len(hist), half)
    if isinstance(key, str):
        got = [(ln[key], x) for ln, x in zip(hist, w) if ln[key] != NONE]
    else:
        got = [(tuple(ln[k] for k in key), x) for ln, x in zip(hist, w) if all(ln[k] != NONE for k in key)]
    tot = sum(x for _, x in got)
    return None if tot <= 0 else sum(x for v, x in got if v == value) / tot


def mean(xs):
    xs = [x for x in xs if x is not None]
    return None if not xs else float(np.mean(xs))


def scores(hist, cand, roles, half=HALF):
    """候補 1 つの、読み方ごとの点。roles は、使って良い席（両方の候補で分かっている席）。"""
    last = hist[-1]
    use = [r for r in roles if cand[r] != NONE]
    prs = [p for p in PAIRS if p[0] in use and p[1] in use]
    by = {r: share(hist, r, cand[r], half) for r in use}
    pair = mean([share(hist, p, (cand[p[0]], cand[p[1]]), half) for p in prs])
    role = mean(by.values())
    newest = {r: next((ln[r] for ln in reversed(hist) if ln[r] != NONE), None) for r in use}
    goal = next((ln["目標"] for ln in reversed(hist) if ln["目標"] != NONE), None)
    under = dict(newest)                                    # 物は、今の目標が続いている行の中だけから取る
    if "物" in under:
        under["物"] = None
        for ln in reversed(hist):
            if ln["目標"] != NONE and ln["目標"] != goal:
                break
            if ln["物"] != NONE:
                under["物"] = ln["物"]
                break
    cue = {r: last[r] for r in ROLES if last[r] != NONE}    # 最後の行で分かっている席
    bundle = {r: cue.get(r) for r in use}
    for r in use:
        if bundle[r] is None and cue:
            for ln in reversed(hist[:-1]):
                if ln[r] != NONE and all(ln[k] == v for k, v in cue.items()):
                    bundle[r] = ln[r]
                    break
    s = {
        "手掛かりで束を引く": mean([float(bundle[r] == cand[r]) for r in use if bundle[r] is not None]),
        "目標の下に物": mean([float(under[r] == cand[r]) for r in use if under[r] is not None]),
        "前の行だけ": mean([float(last[r] == cand[r]) for r in use if last[r] != NONE]),
        "席ごとの最新の値": mean([float(newest[r] == cand[r]) for r in use if newest[r] is not None]),
        "人物だけ": by.get("人物"),
        "役割別の数え": role,
        "組の数え": pair,
        "役割別と組": mean([role, pair]),
    }
    for r in ROLES:
        s[r + "を除く"] = mean([v for k, v in by.items() if k != r])
    return s


def auc(pos, neg):
    pos, neg = np.asarray(pos, dtype=np.float64), np.asarray(neg, dtype=np.float64)
    if not len(pos) or not len(neg):
        return None
    a = np.concatenate([pos, neg])
    _, inv, cnt = np.unique(a, return_inverse=True, return_counts=True)
    rank = (np.cumsum(cnt) - (cnt - 1) / 2.0)[inv]
    return float((rank[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def measure(qs, half=HALF, probe=3, detail=None):
    conds = sorted({q["条件"] for q in qs})
    hit = {n: {c: [] for c in conds} for n in NAMES}
    tie = {n: 0 for n in NAMES}
    miss = {n: ([], []) for n in NAMES}                     # 切れ目の行、続きの行（履歴の 2 行目から後の全部）
    pmiss = {n: ([], []) for n in NAMES}                    # 同じ物を、検査の行（probe 行目）だけで
    for q in qs:
        A, B = q["候補"]["A"], q["候補"]["B"]
        roles = [r for r in ROLES if A[r] != NONE and B[r] != NONE]
        sa, sb = scores(q["履歴"], A, roles, half), scores(q["履歴"], B, roles, half)
        for n in NAMES:
            a, b = sa[n], sb[n]
            if a is None or b is None or a == b:
                tie[n] += 1
                hit[n][q["条件"]].append(0.5)
                if detail is not None:
                    detail.setdefault(n, {})[q["問"]] = 0.5
            else:
                hit[n][q["条件"]].append(float(("A" if a > b else "B") == q["正解"]))
                if detail is not None:                      # 問ごとの当たり（対の採点に使う）
                    detail.setdefault(n, {})[q["問"]] = hit[n][q["条件"]][-1]
        H = q["履歴"]
        for t in range(1, len(H)):
            s = scores(H[:t], H[t], list(ROLES), half)
            for n in NAMES:
                if s[n] is not None:
                    miss[n][0 if H[t]["切れ目"] else 1].append(1.0 - s[n])
                    if t + 1 == (probe if probe > 0 else len(H)):   # probe が 0 なら、履歴の最後の行
                        pmiss[n][0 if H[t]["切れ目"] else 1].append(1.0 - s[n])
    out = dict(問の数=len(qs), 当てずっぽう=0.5, 半減期=half, 検査の行=probe, 条件ごとの問=[len(hit[NAMES[0]][c]) for c in conds], 条件=conds, 読み方={})
    for n in NAMES:
        allq = [x for c in conds for x in hit[n][c]]
        a = auc(*miss[n])
        b = auc(*pmiss[n])
        out["読み方"][n] = dict(当たり=round(float(np.mean(allq)), 4), 同点=tie[n],
                              条件ごと={c: round(float(np.mean(hit[n][c])), 4) for c in conds},
                              切れ目の見分け=None if a is None else round(a, 4), 切れ目の行=len(miss[n][0]), 続きの行=len(miss[n][1]),
                              検査の行の見分け=None if b is None else round(b, 4), 検査の行の切れ目=len(pmiss[n][0]), 検査の行の続き=len(pmiss[n][1]))
    n = len(qs)
    out["揺れ"] = round(float(0.5 / np.sqrt(n)), 4) if n else None    # 当てずっぽうの時の 1 シグマ
    return out


def read_aux(path):
    """補助表（タブ区切り、UTF-8。キーは 問・役・行）→ {(問, 役, 行): 行の dict}。
    研究担当の案（掲示板の話題 2 の #19）の欄: 言及場所 / 現在地 / 移動の状態 / 移動先 / 作業ID / 作業の状態 / 対ID。
    欄は有る物だけ読む。読み方には渡さない（採点と、比べ役の入力にだけ使う）。"""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            out[(row["問"].strip(), row["役"].strip(), int(row.get("行") or 0))] = {k: (v or "").strip() for k, v in row.items()}
    return out


def pairs_of(aux):
    """補助表 → {対ID: [問…]}（対ID が空や「-」の行は除く）。"""
    out = {}
    for (q, _, _), row in aux.items():
        p = row.get("対ID", "")
        if p and p != NONE and q not in out.setdefault(p, []):
            out[p].append(q)
    return out


def pair_score(detail, pairs):
    """detail: measure(…, detail={}) が埋めた {読み方: {問: 当たり}}。pairs: {対ID: [問…]}。
    → 読み方ごとに、対の全部の問いに当たった対の数、1 つだけ当たった対の数、全部外した対の数（同点 .5 は当たりに数えない）。"""
    out = {}
    for n, by in detail.items():
        both = one = none = 0
        for qs in pairs.values():
            got = [by.get(q) == 1.0 for q in qs if q in by]
            if len(got) < 2:
                continue
            both += all(got)
            none += not any(got)
            one += any(got) and not all(got)
        tot = both + one + none
        out[n] = dict(対の数=tot, 両方当たり=both, 片方だけ=one, 両方外れ=none, 両方当たりの割合=round(both / tot, 4) if tot else None)
    return out
