"""I49zzzn: 人が話した話し合いで、話題が寄り道から戻る所の「続き」を、文だけで選べるか（未確定の試し。数えだけ）。

90〜93 節の表は作った会話で、戻る合図の行が戻る先の語を口にする作りだった。ここでは、人が話した対話に人が付けた話題の印を、
問いを作る所と採点にだけ使う。読み方に渡すのは、その時点までの発話の文と、2 つの候補の文だけ。話し手の印も渡さない。

対話 = [(話題の印, 発話の文)] の並び。場面 = 同じ印が続く区間。
問い（位置 s の発話までを履歴にして、次の発話 s+1 が正解の候補。外れの候補は、同じ対話のもっと後の発話）:
  戻る          s は場面の初めの発話で、その話題は前にも出ている（寄り道から戻った所）。s+1 も同じ話題。
                外れ = s より後で初めに出る「直前の場面の話題」の発話（今出てきたばかりの話題の、まだ見ていない発話）
  初めて替わる  s は場面の初めで、その話題は初めて。ほかは「戻る」と同じ
  続く          s は場面の 2 つ目から後の発話。s+1 も同じ話題。外れ = 後で初めに出る「1 つ前の場面の話題」の発話
  外れの候補が作れない所（後にその話題が出ない）、s+1 が別の話題の所は、問いにしない（数は出す）。
  短い発話（相づち）が多いので、候補が 2 つとも min_len 文字以上の問いだけにした数も出す。

読み方（文字 2 つの並びの数えの cos。I49zzzk と同じ）:
  前の行だけ        発話 s と候補の近さ
  履歴の全部（h）    履歴の各発話と候補の近さを、半減期 h で薄めて足す
  束を引く（w）      発話 s に一番近い、前の発話 j を引く（s の直前 gap 個は除く。すぐ前は寄り道の側だから）。
                    j の周り（j−w 〜 j+w）の発話と候補の近さの平均。w = 0 なら j だけ
確かめの世界: 候補の 2 つの文を、他の問いの候補と入れ替える（I49zzzk の swapped と同じ歩み）。

注意: 正解の候補は合図のすぐ次の発話で、外れは離れた発話。隣どうしは受け答えで語が重なりやすいので、
      「前の行だけ」の当たりには、場面ではなく隣である事の得が入る。

手で置いた物: 文字 2 つの粒、半減期の並び、束の窓 w、除く幅 gap、min_len、外れの候補の決め方。
"""
from __future__ import annotations

import numpy as np

import i49zzzk_text_scene as K

HALVES = (0.5, 4.0, float("inf"))
WINDOWS = (0, 3)
GAP = 1
MIN_LEN = 8
CONDS = ("戻る", "初めて替わる", "続く")
NAMES = ("前の行だけ",) + tuple(f"履歴の全部（{h:g}）" for h in HALVES) + tuple(f"束を引く（{w}）" for w in WINDOWS)


def questions(tags):
    """話題の印の並び → (問いの list, 数)。問い = dict(s, 正解 s+1, 外れ の位置, 条件)。"""
    n = len(tags)
    start = [i == 0 or tags[i] != tags[i - 1] for i in range(n)]
    seen, prev_topic, out = set(), None, []
    st = dict(発話=n, 場面=sum(start), 作れない=0, 次が別の話題=0)
    cur_prev = None                                         # 今の場面の、1 つ前の場面の話題
    for s in range(n - 1):
        if start[s]:
            cur_prev = prev_topic
            cond = None if s == 0 else ("戻る" if tags[s] in seen else "初めて替わる")
        else:
            cond = "続く"
        seen.add(tags[s])
        prev_topic = tags[s]
        if cond is None or cur_prev is None:
            continue
        if tags[s + 1] != tags[s]:
            st["次が別の話題"] += 1
            continue
        wrong = next((j for j in range(s + 2, n) if tags[j] == cur_prev), None)
        if wrong is None:
            st["作れない"] += 1
            continue
        out.append(dict(s=s, 正解=s + 1, 外れ=wrong, 条件=cond))
    return out, st


def scores(G, s, cand, halves=HALVES, windows=WINDOWS, gap=GAP):
    """G: 対話の発話の数え（全部）。s: 合図の発話の位置。cand: 候補の数え。"""
    key = G[s]
    out = {"前の行だけ": K.cos(cand, key)}
    sims = np.array([K.cos(cand, G[i]) for i in range(s + 1)])
    age = s - np.arange(s + 1)
    for h in halves:
        w = np.ones(s + 1) if h == float("inf") else 0.5 ** (age / h)
        out[f"履歴の全部（{h:g}）"] = float((w * sims).sum() / w.sum())
    best, at = -1.0, None
    for j in range(0, s - gap):
        c = K.cos(key, G[j])
        if c >= best:
            best, at = c, j
    for w in windows:
        out[f"束を引く（{w}）"] = None if at is None else float(np.mean(sims[max(0, at - w):min(s - gap, at + w + 1)]))
    return out


def measure(dialogues, min_len=MIN_LEN, swap=False):
    """dialogues: [[(話題の印, 文)]]。→ 条件ごとの当たり（全部の問いと、候補が長い問いだけ）。"""
    items, stats = [], dict(対話=len(dialogues), 発話=0, 場面=0, 作れない=0, 次が別の話題=0)
    for d, D in enumerate(dialogues):
        qs, st = questions([t for t, _ in D])
        for k in ("発話", "場面", "作れない", "次が別の話題"):
            stats[k] += st[k]
        items += [dict(q, 対話=d) for q in qs]
    G = [[K.grams(x) for _, x in D] for D in dialogues]
    L = [[len("".join(x.split())) for _, x in D] for D in dialogues]
    n = len(items)
    pair = [(q["対話"], q["正解"], q["外れ"]) for q in items]
    if swap and n > 1:                                      # 候補を、黄金比の歩みで選んだ他の問いの物と入れ替える
        pair = [pair[(i + 1 + int(np.floor((i + 1) * K.PHI * n))) % n if (i + 1 + int(np.floor((i + 1) * K.PHI * n))) % n != i else (i + 1) % n] for i in range(n)]
    res = {}
    for scope in ("全部の問い", f"候補が {min_len} 文字以上"):
        hit = {m: {c: [] for c in CONDS} for m in NAMES}
        tie = {m: 0 for m in NAMES}
        for i, q in enumerate(items):
            d, good, bad = pair[i]
            if scope != "全部の問い" and min(L[d][good], L[d][bad]) < min_len:
                continue
            sa = scores(G[q["対話"]], q["s"], G[d][good])
            sb = scores(G[q["対話"]], q["s"], G[d][bad])
            for m in NAMES:
                a, b = sa[m], sb[m]
                if a is None or b is None or a == b:
                    tie[m] += 1
                    hit[m][q["条件"]].append(0.5)
                else:
                    hit[m][q["条件"]].append(float(a > b))
        cnt = {c: len(hit[NAMES[0]][c]) for c in CONDS}
        tot = sum(cnt.values())
        res[scope] = dict(問の数=tot, 条件ごとの問=cnt, 揺れ=round(float(0.5 / np.sqrt(tot)), 4) if tot else None, 読み方={
            m: dict(当たり=round(float(np.mean([x for c in CONDS for x in hit[m][c]])), 4) if tot else None, 同点=tie[m],
                    条件ごと={c: (round(float(np.mean(hit[m][c])), 4) if hit[m][c] else None) for c in CONDS}) for m in NAMES})
    return dict(材料の数=stats, 当てずっぽう=0.5, **res)
