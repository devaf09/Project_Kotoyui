"""思考の波の経路 v0.1（責任者の依頼 12/08 22:46、試験部品。通常の入口には繋がない）。

昔の内面の器（i49a_inner_vessel.Vessel: 速さの違う波 20 本、tick で時間が進む）を、今の「受けた時に保存する」経路（物の場所の読み出しの keep）に繋ぐ。
ねらい: 問いの前に、時間の中で動く状態を持つ事。新しい報告は前の報告を消さずに重なり、待つと薄れる事。
決まり（測る前に固定）:
  受ける（receive）: 1 行ごとに keep で場所の行を作る。行頭の話者 = 「 より前の文字列（「 が無ければ話者なし）。
    場所の行の「ほかの名詞」のうち、句が話者と同じ物は除く。残った名詞ごとに (名詞の句, 場所の表示) の組を作る。
    組の鍵 = 既存の文の鍵（文字の二つ組、1024 次元）を「名詞の句＋タブ＋場所の表示」から作り、長さ 1 にした物。
    組ごとに器へ 1 回聞かせる（hear、1 刻み）。ただし同じ (話者, 名詞, 場所) を既に聞かせていたら聞かせず、時間だけ 1 刻み進める（同じ話者の繰り返しは数えない）。
    組が 1 つも無い行は、時間だけ 1 刻み進める（tick）。出典（行の ID・話者）は鍵ごとに残す。
  待つ（wait）: 入力なしで n 刻み進める（tick を n 回）。
  読む（read）: 問いは状態を変えない。候補 = keep の read の履歴に出た場所の表示（問いの物が付いた行の場所、重複は 1 つに）。
    波ごとに、器の波を「今までに聞かせた全部の鍵」で解き直し（重なりを割り戻す最小二乗）、鍵ごとの大きさを出す。
    支持 = いちばん遅い波での大きさ ÷ その波の 1 回ぶん（1 刻みで入れ替わる割合）。問いの物ごとの鍵の支持を、候補の場所ごとに足す。
    判定: 候補が 0 → 未確定。1 つ → その場所。2 つ以上 → 支持の 1 位と 2 位の差が MARGIN（1 回ぶんの半分）以上なら「選好あり」で 1 位を答え、
          足りなければ「割れ」（保留）。どちらでも全部の候補と出典を返す。消さない。
    いちばん速い波での 1 位も並べて返す（最近の報告。判定には使わない）。
未対応: 引用と独立した観測の区別（別の話者が同じ事を言えば 1 回と数える）、支持を別の品の判断に使う所、否定・疑問の行（keep の read が数えない行にした物は候補に入らない）。
手で置いた値: 判定に使う波（いちばん遅い 1 本）、MARGIN = 0.5、組の鍵の作り方（タブでつなぐ）、1 組 = 1 刻み・組の無い行 = 1 刻み、器の形（既定の 20 本・いちばん遅い波 1,024・1024 次元）。
乱数なし。
"""
from __future__ import annotations

import copy

import numpy as np

import i49a_inner_vessel as V
import i49zzzzz_reread_context as RC
import i49zzzzz_shiori_where as W

VERSION = "思考の波の経路 v0.1"
MARGIN = 0.5
QUOTE = "「"
HAVE, SPLIT, ONE, NONE = "選好あり", "割れ", "場所あり", "未確定"


def speaker_of(text):
    return text.split(QUOTE)[0] if QUOTE in text else None


def key_of(noun, place, dims=RC.DIMS):
    k = RC.wave(noun + "\t" + place, dims)
    return (k / np.linalg.norm(k)).astype(np.complex64)


def new(dims=RC.DIMS):
    return dict(版=VERSION, 器=V.Vessel(dims), 保存=dict(版=W.VERSION, 行=[]), 鍵={}, 聞いた=set(), 記録=[])


def receive(state, line, parse):
    """line = {ID, 文}。→ 新しい状態（元は変えない）。"""
    st = copy.deepcopy(state)
    who = speaker_of(line["文"])
    before = len(st["保存"]["行"])
    st["保存"] = W.keep([line], parse, state=st["保存"])
    steps = []
    for row in st["保存"]["行"][before:]:
        for n in row["ほかの名詞"]:
            if n["句"] == who:
                continue
            for p in row["場所"]:
                pair = (n["句"], p["表示"])
                if (who,) + pair in st["聞いた"]:
                    st["器"].tick()
                    steps.append(dict(組=list(pair), した事="数えない（同じ話者の繰り返し）"))
                    continue
                st["聞いた"].add((who,) + pair)
                st["鍵"].setdefault(pair, []).append(dict(ID=line["ID"], 話者=who))
                st["器"].hear(key_of(*pair, dims=st["器"].D))
                steps.append(dict(組=list(pair), した事="聞かせた"))
    if not steps:
        st["器"].tick()
        steps.append(dict(組=None, した事="時間だけ進めた"))
    st["記録"].append(dict(ID=line["ID"], 話者=who, 刻み=steps))
    return st


def wait(state, n):
    st = copy.deepcopy(state)
    for _ in range(int(n)):
        st["器"].tick()
    st["記録"].append(dict(ID=None, 話者=None, 刻み=[dict(組=None, した事="待った", 刻みの数=int(n))]))
    return st


def decode(state):
    """→ {組: 波ごとの大きさ（N 本）}。器の波を、聞かせた全部の鍵で解き直す。"""
    pairs = sorted(state["鍵"])
    if not pairs:
        return {}
    ves = state["器"]
    K = np.stack([key_of(*p, dims=ves.D) for p in pairs]).astype(np.complex128)            # 鍵の数 × 次元
    sol = np.linalg.lstsq(K.T, ves.S.astype(np.complex128).T, rcond=None)[0]                 # 鍵の数 × 波の数
    return {p: np.real(sol[i]) for i, p in enumerate(pairs)}


def read(state, question, parse):
    base = W.read(state["保存"], question, parse)
    ves = state["器"]
    amp = decode(state)
    cands = []
    for h in base["履歴"]:
        for p in h["場所"]:
            if p["表示"] not in cands:
                cands.append(p["表示"])
    out = []
    for c in cands:
        ps = [p for p in amp if p[1] == c and p[0] in base["問いの物"]]
        slow = sum(float(amp[p][-1]) for p in ps) / float(ves.a[-1])
        fast = sum(float(amp[p][0]) for p in ps) / float(ves.a[0])
        out.append(dict(場所=c, 支持=round(slow, 4), 速い波=round(fast, 4),
                        出典=[dict(組=list(p), 行=state["鍵"][p]) for p in ps]))
    rank = sorted(out, key=lambda d: -d["支持"])
    gap = round(rank[0]["支持"] - rank[1]["支持"], 4) if len(rank) > 1 else None
    if not rank:
        status, ans = NONE, []
    elif len(rank) == 1:
        status, ans = ONE, [rank[0]["場所"]]
    elif gap >= MARGIN:
        status, ans = HAVE, [rank[0]["場所"]]
    else:
        status, ans = SPLIT, []
    recent = max(out, key=lambda d: d["速い波"])["場所"] if out else None
    return dict(問い=question, 問いの物=base["問いの物"], 状態=status, 答え=ans, 候補=out, 支持の差=gap, 最近の報告=recent,
                刻み=int(ves.t), 見張り=dict(張り付き=int(ves.watch["張り付き"].sum()), 死んだ=int(ves.watch["死んだ"])))


def summary(state):
    """問いの前の状態の書き出し: 鍵ごとの出典と、速い・まん中・遅い波での大きさ（1 回ぶんを 1 とした値）。"""
    ves = state["器"]
    amp = decode(state)
    mid = ves.N // 2
    return dict(刻み=int(ves.t), 保存した行の数=len(state["保存"]["行"]),
                鍵=[dict(組=list(p), 行=state["鍵"][p], 速い波=round(float(amp[p][0] / ves.a[0]), 4),
                        まん中の波=round(float(amp[p][mid] / ves.a[mid]), 4), 遅い波=round(float(amp[p][-1] / ves.a[-1]), 4))
                   for p in sorted(amp)],
                波の大きさ=[round(float(x), 6) for x in ves.act()[[0, mid, ves.N - 1]]],
                半減期=[round(float(x), 2) for x in ves.half[[0, mid, ves.N - 1]]])
