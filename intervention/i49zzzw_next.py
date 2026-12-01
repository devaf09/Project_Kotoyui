"""I49zzzw: 人が話した話し合いで、「先を予測する」を、片寄りの無い二択で数える（研究担当の組み方 = 掲示板 #70 の Q24 (2)。未確定の試し。数えだけ）。

run96（94 節）の「次の発話を選ぶ」は、戻った話題を見分ける事と混ざり、外れの候補の取り方にも片寄りが有った。ここでは問いを対にする。
対話 = [(話題の印, 発話の文)] と、発話ごとの話し手。印は、問いを作る所と分け方にだけ使う。読み方に渡すのは文だけ。
時点 t: 履歴 = 直前の W 発話 [t-W, t)。未来 = 先読みの距離 D を空けた B 発話 [t+D, t+D+B)。未来の B 発話の話題が 1 つの時点だけ使う。
時点の種類（3 つ）:
  同じ話題の続き   履歴の W 発話も未来も、全部が同じ話題。
  切れ目のすぐ後   履歴の最後の発話と未来は同じ話題だが、履歴の中に前の話題の発話が残っている（話題が替わった直後）。
  別の話題へ       未来の話題が、履歴の最後の発話の話題と違う（ここから話題が替わる）。
対: 同じ対話・同じ種類の 2 つの時点 t1 < t2。未来の話題が違う。4 つの区間（履歴 1・未来 1・履歴 2・未来 2）は重ねない。
    候補の初めの発話の話し手が同じ（どちらの問いでも、話し手の続き・交代だけでは選べない）。
    外れの候補の話題が、その履歴の最後の発話の話題と同じに成る対は取らない（「別の話題へ」で、続けて話題が替わると、早い側の正解が遅い側の履歴の話題そのものに成る。逆向きの罠）。対どうしも重ねない（前の対の終わりより後から次の対を取る）。
問い: 履歴 1 に候補 A（未来 1）・B（未来 2）を出す → 正解 A。履歴 2 に同じ A・B を出す → 正解 B。
      候補そのものの好み（長さ、言い回し）だけで選ぶ読み方は、対の片方しか当たらない。対の両方が当たった割合（当てずっぽう .25）と、問いごとの当たり（.5）を出す。
読み方: 履歴の W 発話と、候補の B 発話の、文字 2 つ組の数えの cos（そのまま / 珍しさの重み付き。重みは他の対話の発話だけで数える）。同点は半分。
確かめの世界: 履歴を、別の対（黄金比の歩みでずらした先）の同じ側の履歴と入れ替える。文と候補の結び付きが切れるので、問いごとの当たりは .5 に成るはず。
注意: 候補 A は履歴 1 のすぐ後、候補 B は離れた後の発話。これは「候補を与えた二択の、その場の続きの予測」で、話し合いの先が 1 つに決まるとは限らない。
乱数は使わない。手で置いた物: W・B・D の並び、文字 2 つ組、近さ = cos、対の取り方（前から順に、一番近い相手）、複数の印の内の初めの印を使う事（run96 と同じ）。
"""
from __future__ import annotations

import numpy as np

import i49zzzk_text_scene as K
import i49zzzl_word_scene as L
import i49zzzn_return as R

KINDS = ("同じ話題の続き", "切れ目のすぐ後", "別の話題へ")
READS = ("文字の数え", "文字の数え・珍しさ")
GRID = ((3, 1, 0), (3, 3, 0), (3, 1, 2), (3, 3, 2), (5, 3, 0))        # (W, B, D)


def points(tags, W, B, D):
    """→ {種類: [t]} と、外した時点の数（未来の話題が混ざる）。"""
    out, mixed = {k: [] for k in KINDS}, 0
    for t in range(W, len(tags) - D - B + 1):
        fut = tags[t + D:t + D + B]
        if len(set(fut)) != 1:
            mixed += 1
            continue
        if fut[0] != tags[t - 1]:
            out[KINDS[2]].append(t)
        elif len(set(tags[t - 1:t + D + B])) == 1:
            out[KINDS[0] if len(set(tags[t - W:t])) == 1 else KINDS[1]].append(t)
        else:
            mixed += 1                                        # 間に別の話題を挟んで同じ話題へ戻る時点は、どちらの種類にも入れない
    return out, mixed


def pairs(tags, speakers, pts, W, B, D):
    """→ [(t1, t2)] と、相手が見つからなかった時点の数。対どうしも、4 つの区間も重ねない。"""
    out, alone, pos = [], 0, 0
    span = D + B + W                                          # t1 の未来の終わりから、t2 の履歴の初めまで
    i = 0
    while i < len(pts):
        t1 = pts[i]
        if t1 - W < pos:
            i += 1
            continue
        t2 = next((t for t in pts[i + 1:] if t >= t1 + span and tags[t + D] != tags[t1 + D] and speakers[t + D] == speakers[t1 + D]
                   and tags[t + D] != tags[t1 - 1] and tags[t1 + D] != tags[t - 1]), None)       # 外れの候補が、履歴の今の話題と同じに成らない様にする
        if t2 is None:
            alone += 1
            i += 1
            continue
        out.append((t1, t2))
        pos = t2 + D + B
        i += 1
    return out, alone


def build(dialogues, speakers, W, B, D):
    """→ 種類ごとの対の並び [dict(d, t1, t2, same_last=履歴の最後の話し手も同じか)] と、数えた物。"""
    out, stat = {k: [] for k in KINDS}, {k: dict(時点=0, 相手無し=0, 対話=0) for k in KINDS}
    mixed = 0
    for d, (dlg, sp) in enumerate(zip(dialogues, speakers)):
        tags = [t for t, _ in dlg]
        pts, m = points(tags, W, B, D)
        mixed += m
        for k in KINDS:
            ps, alone = pairs(tags, sp, pts[k], W, B, D)
            stat[k]["時点"] += len(pts[k])
            stat[k]["相手無し"] += alone
            stat[k]["対話"] += bool(ps)
            out[k] += [dict(d=d, t1=a, t2=b, same_last=sp[a - 1] == sp[b - 1]) for a, b in ps]
    return out, dict(未来の話題が混ざる時点=mixed, 種類ごと=stat)


def _pick(sa, sb):
    return 0.5 if sa == sb else float(sa > sb)


def measure(dialogues, speakers, grid=GRID, detail=False):
    G = [[K.grams(t) for _, t in dlg] for dlg in dialogues]
    IDF = [R.idf_of([g for e, gs in enumerate(G) if e != d for g in gs]) for d in range(len(G))]
    res, det = [], []
    for W, B, D in grid:
        prs, stat = build(dialogues, speakers, W, B, D)
        row = dict(履歴の幅=W, 候補の幅=B, 先読みの距離=D, 外した物=stat, 種類ごと={})
        for k in KINDS:
            ps = prs[k]
            row["種類ごと"][k] = dict(対=len(ps), 問い=2 * len(ps), 使えた対話=len({p["d"] for p in ps}), 履歴の最後の話し手も同じ対=sum(p["same_last"] for p in ps), 読み方={})
            if not ps:
                continue
            sh = R.golden_shift(len(ps))
            for r in READS:
                def rep(d, a, b):
                    return R._sum(G[d], a, b, None if r == READS[0] else IDF[d])
                H = [(rep(p["d"], p["t1"] - W, p["t1"]), rep(p["d"], p["t2"] - W, p["t2"])) for p in ps]
                C = [(rep(p["d"], p["t1"] + D, p["t1"] + D + B), rep(p["d"], p["t2"] + D, p["t2"] + D + B)) for p in ps]
                real, null = [], []
                for i, p in enumerate(ps):
                    a, b = C[i]
                    for hs, bag in ((H[i], real), (H[sh[i]], null)):
                        q1 = _pick(L.cos_cnt(hs[0], a), L.cos_cnt(hs[0], b))          # 正解 A
                        q2 = _pick(L.cos_cnt(hs[1], b), L.cos_cnt(hs[1], a))          # 正解 B
                        bag.append((q1, q2))
                    det.append(dict(W=W, B=B, D=D, 種類=k, 読み方=r, 対話=p["d"], t1=p["t1"], t2=p["t2"], 問い1=real[-1][0], 問い2=real[-1][1]))
                f = lambda xs: round(float(np.mean(xs)), 4) if len(xs) else None
                sub = [x for x, p in zip(real, ps) if p["same_last"]]
                row["種類ごと"][k]["読み方"][r] = dict(
                    問いごとの当たり=f([v for x in real for v in x]), 対の両方当たり=f([x[0] == 1 and x[1] == 1 for x in real]), 片方だけ=f([(x[0] == 1) != (x[1] == 1) for x in real]),
                    早い側の問い=f([x[0] for x in real]), 遅い側の問い=f([x[1] for x in real]), 同点の問い=sum(v == 0.5 for x in real for v in x),
                    話し手の組まで揃う対の当たり=f([v for x in sub for v in x]), 確かめの世界=f([v for x in null for v in x]), 確かめの世界の両方当たり=f([x[0] == 1 and x[1] == 1 for x in null]),
                    揺れ=round(0.5 / (2 * len(ps)) ** 0.5, 4))
        res.append(row)
    return (res, det) if detail else res
