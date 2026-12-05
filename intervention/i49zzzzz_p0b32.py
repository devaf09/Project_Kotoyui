"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #346）: run150 の 1 会話で、話し手への呼び掛けの位置だけを替えた 2 版を、
114 節の開いている問いの板（`board_run`）に中身を替えずに読ませ、対象の選び方が呼び掛けの位置に依るかを見る（176 節、公開の 1 例の対照）。

部品: `i49zzzzz_writer_reference` の `utterances` と `board_run`。版は BOARDS の 3 つ。候補・照会対象・設定は固定。
記録する物: 開いた問い（問いの代わりの区間を含む）、絞る前の残り、各発話に最終発話の話し手の印が出るか（宛先の位置）、
最終発話に他の話し手の印が出るか（呼び掛けの位置）、絞り（無し / 呼び掛け / 宛先）、最後に選んだ名前。
語の列は渡さない（区間に候補が 2 つ並ぶ時だけ使う所で、この会話には無い）。状態は読まない（#346 の範囲外）。
文は研究担当と書き手の物で、リポジトリには入れない（数と名前の札だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import i49zzzzz_writer_reference as W

BOARDS = W.BOARDS


def _q(q):
    return dict(誰=q["誰"], 候補=list(q["候補"]), 発話=q["k"], 閉=q["閉"])


def read_one(history, cands):
    us = [(w, x, []) for w, x in W.utterances(history)]
    fin_who, fin_text = us[-1][0], us[-1][1]
    labels = sorted({w for w, _, _ in us if len(w) > 1})
    pos = dict(話し手=[w for w, _, _ in us],
               最終発話の話し手の印が出る発話=[k for k, (_, x, _) in enumerate(us, 1) if fin_who in labels and fin_who in x],
               最終発話に出る他の話し手の印=[w for w in labels if w != fin_who and w in fin_text])
    out = {}
    for name, kw in BOARDS.items():
        b = W.board_run(dict(発話=us, 候補=list(cands)), **kw)
        out[name] = dict(開いた=[_q(q) for q in b["開いた"]], 絞る前の残り=[_q(q) for q in b["残り"]],
                         絞り=b["絞り"], 選んだ名前=b["対象"], 問いの発話=b["k"])
    return dict(位置=pos, 板=out)


def measure(mat):
    return dict(候補=mat["候補"], 照会対象=mat["照会対象"], 版={v: read_one(h, mat["候補"]) for v, h in mat["版"].items()})


if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(measure(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=1))
