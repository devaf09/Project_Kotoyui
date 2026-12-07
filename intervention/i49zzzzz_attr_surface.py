"""返事の対象を語板の属性で選ぶ比べ v0.1（掲示板 #535・#536、持ち主の案「属性全体を浮かび上がらせる」。試験側の部品）。

入力の 1 件 = {id, lines}。最後の行 = 返事の行。候補 = 最後の行より前で「」を持つ行（i49zzzzz_situation200 と同じ）。
行の語 = 解析器の出力の内、品詞が CONTENT の語（見出し語, 品詞）。語板に項目が無い語は、そのまま「項目なし」に記録して使わない（近い語へ落とさない）。
行の向き = 語ごとの属性の向き（大きさ 1）の和（重みなし）。点 = 返事の行の向き（大きさ 1）と、候補の行の向き（大きさ 1）の内積。一番大きい候補を選ぶ。同点・向きが作れない時は「選べない」。
方式（どれも、どの属性を使うかを場面ごとに人が選ばない。④ だけは人が帯を指定する「補助付き」の対照）:
  ② 全帯          語板の属性を全部そのまま使う。
  ⑤ 平均を引く     語板の全項目の向き（大きさ 1）の平均を、語ごとの向きから引いてから使う（みんなが持つ属性が沈む。語板から一度だけ決まる）。
  ④ 帯を指定       指定した帯だけの語板で ② と同じ（補助付き）。
③「候補どうしの差」について: 候補が二つの時、共通の部分（二つの平均）を引いた差と照らして選ぶのは、② の点の大小で選ぶのと同じ選択になる（差 d1 = -d2 なので）。
  そこで ③ は別の選び方としては数えず、② と ⑤ のそれぞれで「差に残った属性」= 返事の向き × (選んだ候補の向き − もう一方) の寄与が大きい属性の名前を記録する。
① 文字の二つ組の波は i49zzzzz_situation200 の出力をそのまま使う（ここでは計算しない）。
乱数なし。手で置いた値: CONTENT の品詞、行の向きを和にする事、平均を引く形、寄与を上から TOP 個残す事。
"""
from __future__ import annotations

import numpy as np

import i49zzzzz_situation200 as S

VERSION = "属性で対象を選ぶ比べ v0.1"
CONTENT = ("NOUN", "PROPN", "VERB", "ADJ")
TOP = 5


def _unit(v):
    if v is None:
        return None
    v = np.real(np.asarray(v)).astype(np.float64)
    n = float(np.linalg.norm(v))
    return v / n if n > 0 else None


def global_mean(attr):
    """語板の全項目（見出し語 × 品詞の行）の向き（大きさ 1）の平均。"""
    m = np.zeros(attr.n_attr, dtype=np.float64)
    n = 0
    for rows in attr.by.values():
        for _, row in rows:
            norm = sum(r * r for r in row.values()) ** 0.5
            if norm > 0:
                for i, r in row.items():
                    m[i] += r / norm
                n += 1
    return m / n if n else m


def words_of(line, parse):
    return [(t[1], t[2]) for t in parse(line) if t[2] in CONTENT]


def line_vec(words, attr, mean=None):
    """→ (向き か None, 項目の有った語, 項目の無い語)。"""
    acc, hit, miss = np.zeros(attr.n_attr, dtype=np.float64), [], []
    for w in words:
        v = _unit(attr.of(w))
        if v is None:
            miss.append(w[0])
            continue
        if mean is not None:
            v = _unit(v - mean)
            if v is None:
                miss.append(w[0])
                continue
        acc += v
        hit.append(w[0])
    return _unit(acc), hit, miss


def names_of(attr):
    out = [None] * attr.n_attr
    for (band, k), i in attr.ix.items():
        out[i] = f"{band}:{k}"
    return out


def decide(item, parse, attr, mean=None):
    lines = item["lines"]
    last = len(lines)
    cands = [i + 1 for i, s in enumerate(lines[:-1]) if S.speech(s) is not None]
    r, rhit, rmiss = line_vec(words_of(lines[last - 1], parse), attr, mean)
    cv, info = {}, {}
    for c in cands:
        v, hit, miss = line_vec(words_of(lines[c - 1], parse), attr, mean)
        cv[c] = v
        info[c] = dict(項目の有った語=hit, 項目なし=miss)
    out = dict(候補=cands, 返事の行=dict(項目の有った語=rhit, 項目なし=rmiss), 候補の行=info, 点=None, 選んだ行=None, 差に残った属性=None)
    if r is None or not cands or any(v is None for v in cv.values()):
        return out
    sc = {c: float(r @ cv[c]) for c in cands}
    out["点"] = {c: round(v, 6) for c, v in sc.items()}
    top = max(sc.values())
    best = [c for c in cands if sc[c] == top]
    if len(best) != 1:
        return out
    out["選んだ行"] = best[0]
    if len(cands) == 2:
        other = next(c for c in cands if c != best[0])
        contrib = r * (cv[best[0]] - cv[other])
        nm = names_of(attr)
        order = np.argsort(-contrib, kind="stable")[:TOP]
        out["差に残った属性"] = [dict(属性=nm[i], 寄与=round(float(contrib[i]), 6)) for i in order if contrib[i] > 0]
    return out


def run(items, parse, attr, attr_band=None):
    """→ {id: {方式: 出力}}。attr_band = 帯を指定した語板（④、無ければ省く）。"""
    mean = global_mean(attr)
    out = {}
    for it in items:
        d = {"② 全帯": decide(it, parse, attr), "⑤ 平均を引く": decide(it, parse, attr, mean)}
        if attr_band is not None:
            d["④ 帯を指定（補助付き）"] = decide(it, parse, attr_band)
        out[it["id"]] = d
    return out
