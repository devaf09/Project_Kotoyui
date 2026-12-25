"""票の板 v0.1（完成の道。docs/completion_track.md の 4 節）。

ねらい: 「この行は確かめの返事か」「この名詞は場所か」を、手で書いた語の一覧ではなく、教えた例から決める。
考え方（期待 − 観測）: 例を 1 つずつ見て、板の読み（期待）が教えた札（観測）と違った時だけ、板を直す。合っていれば何もしない。
  板 = 手がかり（文字列）ごとの、札への票。読む時は、その例の手がかりの票を札ごとに足し、いちばん多い札を取る。
  直し方: 外れた時、その例の手がかり全部について、教えた札に +1、読んだ札に −1。
  例を見る順は、渡された順のまま（乱数なし）。何周かして、1 周の外れが 0 に成れば止まる。
  読む時に使うのは、途中の板を全部足して割った物（平らにした板）。終わりの方の例にだけ合わせ過ぎるのを避ける為。
使い方:
  board = teach(rows, labels)             # rows = [(手がかりの並び, 札)]。labels = 札の並び（同点の時は先の札）
  label, votes = read(board, feats)       # votes = {札: 票}
  save(board, path) / load(path)
手で置いた値: 回る数の上限（PASSES）。しきい値は無い（票の多い札を取るだけ）。
乱数なし。
"""
from __future__ import annotations

import json

VERSION = "票の板 v0.1"
PASSES = 30


def teach(rows, labels, passes=PASSES):
    """rows = [(手がかりの並び, 札)]。→ 板 {版, 札, 票: {手がかり: [札ごとの票]}, 教えた数, 回った数, 最後の周の外れ}。"""
    labels = list(labels)
    idx = {lab: i for i, lab in enumerate(labels)}
    n = len(labels)
    w, tot, stamp = {}, {}, {}          # 今の板、足し込み、最後に足し込んだ刻み
    step, wrong, used = 0, 0, 0

    def flush(f):
        row = w[f]
        acc = tot.setdefault(f, [0.0] * n)
        gap = step - stamp.get(f, 0)
        if gap:
            for i in range(n):
                acc[i] += gap * row[i]
        stamp[f] = step

    for used in range(1, passes + 1):
        wrong = 0
        for feats, lab in rows:
            step += 1
            score = [0.0] * n
            for f in feats:
                row = w.get(f)
                if row:
                    for i in range(n):
                        score[i] += row[i]
            got = max(range(n), key=lambda i: (score[i], -i))
            want = idx[lab]
            if got != want:
                wrong += 1
                for f in set(feats):
                    if f not in w:
                        w[f] = [0.0] * n
                        stamp[f] = step - 1
                    flush_at = step - 1                     # この例の前までの分を足し込んでから直す
                    row = w[f]
                    acc = tot.setdefault(f, [0.0] * n)
                    gap = flush_at - stamp[f]
                    if gap:
                        for i in range(n):
                            acc[i] += gap * row[i]
                    stamp[f] = flush_at
                    row[want] += 1.0
                    row[got] -= 1.0
        if wrong == 0:
            break
    for f in w:
        flush(f)
    flat = {f: [round(x / step, 6) for x in tot[f]] for f in w if any(tot[f])} if step else {}
    return dict(版=VERSION, 札=labels, 票=flat, 教えた数=len(rows), 回った数=used, 最後の周の外れ=wrong)


def read(board, feats):
    """→ (札, {札: 票})。手がかりが 1 つも板に無ければ、票は全部 0 で、先頭の札。"""
    labels = board["札"]
    score = [0.0] * len(labels)
    tab = board["票"]
    for f in feats:
        row = tab.get(f)
        if row:
            for i in range(len(labels)):
                score[i] += row[i]
    got = max(range(len(labels)), key=lambda i: (score[i], -i))
    return labels[got], dict(zip(labels, score))


def save(board, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(board, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
