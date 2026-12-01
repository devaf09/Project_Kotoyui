"""I49zzzs 段 3: 作業の鍵を、本文から推定する（研究担当の返事 Q16 = 掲示板 #52。未確定の試し）。状態は正しく渡す。

run116 は作業ごとに 1 つの記号（鍵）を渡していた。run117 で、同じ作業を言う行どうしの文の鍵は .13 しか似ない、と分かった。ここでは「この行は、前に出たどの作業の話か」を文だけから決める所を測る。
話 = 1 つの問いの履歴の内、作業を言う行の並び（行ごとに 作業・状態・文・語）。行は順に来る。後の行は、前の行だけを見る。
鍵の作り（KINDS）:
  文字の波       文字 2 つ組の波の和の位相（run117 と同じ）
  文字の数え     文字 2 つ組の数えの cos
  見出し語       内容語の見出し語の数えの cos（I49zzzl の Rep）
  属性           内容語の、語板の属性の向きの和の cos
  見出し語 + 属性  上の 2 つの平均
数える物（どれも閾を手で置かない）:
  分かれ具合         同じ作業の行の組の近さが、違う作業の行の組の近さを上回る割合（run117 と同じ）
  再言及の見分け     前に出た作業をまた言う行で、一番近い前の行が同じ作業か（当てずっぽう = 前の行の内、同じ作業の行の割合の平均）
  初めてか再びか     前の行との一番大きい近さで、再言及の行と初めての行を分けられる割合（半々 = .5）
  状態を読む         一番近い前の行の状態を返す。正しい答え = 同じ作業の、一番新しい前の行の状態。比べ役: 直前の行の状態
  一番良い境での誤り 「近さが境より上なら、一番近い前の行の作業。下なら新しい作業」と決めた時の、誤って 1 つにまとめた行（違う作業に入れた）と、誤って分けた行（再言及を新しいとした）。
                     境は誤りの合計が一番少ない所（答えを見て選ぶので、上の限り）。
  戻りの距離ごと     再言及の行を、同じ作業の一番新しい前の行までの行の数で 3 つに分けた時の、再言及の見分け（行の数と当たり。長い履歴用。run138）。
  結んで足す         文字の波だけ。前の行の（文の鍵 × 状態の波）を足した波から、今の行の文の鍵で状態を読む（I49zzzs の BIND。鍵を渡さない形）。
乱数は使わない。手で置いた物: 鍵の作り 5 通り、次元、状態の波の作り（I49zzzs の waves）。
"""
from __future__ import annotations

import numpy as np

import i49zzzl_word_scene as L
import i49zzzs_bind_state as M
import i49zzzt_books as B

KINDS = ("文字の波", "文字の数え", "見出し語", "属性", "見出し語 + 属性")
GAPS = (("直前の行が同じ作業", 1, 1), ("2〜3 行前", 2, 3), ("4 行より前", 4, 10 ** 9))   # 同じ作業の一番新しい前の行までの行の数（run138。長い履歴用）
WORD = {"見出し語": "見出し語", "属性": "属性", "見出し語 + 属性": "両方"}


def sims(story, kind, dims=1024, rep=None):
    """話の行どうしの近さの表（n × n）。"""
    n = len(story)
    out = np.zeros((n, n), dtype=np.float32)
    if kind == "文字の波":
        k = np.asarray([M.text_key(r["文"], dims) for r in story])
        return (np.real(k.conj() @ k.T) / dims).astype(np.float32)
    if kind == "文字の数え":
        reps = [B.grams("".join(r["文"].split())) for r in story]
        f = L.cos_cnt
    else:
        rep = rep or L.Rep()
        reps = [rep.of(r["語"]) for r in story]
        f = lambda a, b: L.near(a, b, WORD[kind])
    for i in range(n):
        for j in range(n):
            out[i, j] = f(reps[i], reps[j])
    return out


def _auc(pos, neg):
    if not len(pos) or not len(neg):
        return None
    a, b = np.asarray(pos, dtype=np.float64)[:, None], np.asarray(neg, dtype=np.float64)[None, :]
    return round(float(np.mean((a > b) + 0.5 * (a == b))), 4)


def walk(story, s):
    """行を順に見る。→ 行ごとの dict(i, re=再言及か, nn=一番近い前の行, best=その近さ, hit=nn が同じ作業か, chance, want=正しい状態)。初めの行は入れない。"""
    recs = []
    for i in range(1, len(story)):
        prev = [j for j in range(i) if story[j]["作業"] == story[i]["作業"]]
        nn = int(np.argmax(s[i, :i]))                      # 同点は古い方
        recs.append(dict(i=i, re=bool(prev), nn=nn, best=float(s[i, nn]), hit=story[nn]["作業"] == story[i]["作業"], chance=len(prev) / i, gap=(i - prev[-1]) if prev else None,
                         want=story[prev[-1]]["状態"] if prev else None, got=story[nn]["状態"], last=story[i - 1]["状態"]))
    return recs


def best_cut(recs):
    """境を全部試して、誤りの合計が一番少ない所。→ dict(誤って 1 つにまとめた, 誤って分けた, 行)。"""
    cuts = sorted({r["best"] for r in recs}) + [float("inf")]
    best = None
    for c in cuts:
        merge = sum(1 for r in recs if r["best"] >= c and not r["hit"])
        split = sum(1 for r in recs if r["best"] < c and r["re"])
        if best is None or merge + split < best[0] + best[1]:
            best = (merge, split)
    return {"誤って 1 つにまとめた": best[0], "誤って分けた": best[1], "行": len(recs)} if recs else {"行": 0}


def bind_read(story, dims=1024):
    """文字の波の鍵で結んで足し、再言及の行で状態を読む。→ (当たり, 再言及の行の数)。"""
    names = sorted({r["状態"] for r in story})
    if not names:
        return 0, 0
    sw = dict(zip(names, M.waves(len(names), dims, skip=64)))
    keys = [M.text_key(r["文"], dims) for r in story]
    mem, hit, n = np.zeros(dims, dtype=np.complex64), 0, 0
    for i, r in enumerate(story):
        prev = [j for j in range(i) if story[j]["作業"] == r["作業"]]
        if prev:
            out = keys[i].conj() * mem
            got = max(names, key=lambda nm: float(np.real(np.vdot(sw[nm], out))))
            hit += got == story[prev[-1]]["状態"]
            n += 1
        mem = mem + keys[i] * sw[r["状態"]]
    return hit, n


def measure(stories, kind, dims=1024, attr_of=None, detail=False):
    rep = L.Rep(attr_of)
    same, diff, recs = [], [], []
    for si, story in enumerate(stories):
        s = sims(story, kind, dims, rep)
        for i in range(len(story)):
            for j in range(i + 1, len(story)):
                (same if story[i]["作業"] == story[j]["作業"] else diff).append(float(s[i, j]))
        for r in walk(story, s):
            recs.append(dict(話=si, **r))
    if detail:
        return recs
    re = [r for r in recs if r["re"]]
    frac = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    out = {"鍵": kind, "同じ作業の組": len(same), "違う作業の組": len(diff), "分かれ具合": _auc(same, diff),
           "再言及の行": len(re), "初めての行": len(recs) - len(re), "再言及の見分け": frac([r["hit"] for r in re]), "当てずっぽう": frac([r["chance"] for r in re]),
           "初めてか再びか": _auc([r["best"] for r in re], [r["best"] for r in recs if not r["re"]]),
           "状態を読む": frac([r["got"] == r["want"] for r in re]), "直前の行の状態": frac([r["last"] == r["want"] for r in re]), "一番良い境での誤り": best_cut(recs)}
    out["戻りの距離ごと"] = {nm: dict(行=sum(1 for r in re if lo <= r["gap"] <= hi), 当たり=sum(1 for r in re if lo <= r["gap"] <= hi and r["hit"]),
                                    当てずっぽう=frac([r["chance"] for r in re if lo <= r["gap"] <= hi])) for nm, lo, hi in GAPS}
    if kind == "文字の波":
        hn = [bind_read(st, dims) for st in stories]
        out["結んで足す"] = frac([1] * sum(h for h, _ in hn) + [0] * (sum(n for _, n in hn) - sum(h for h, _ in hn)))
    return out
