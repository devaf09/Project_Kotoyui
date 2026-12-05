"""I49zzzzz P0-B の続き（研究担当の指定 = 掲示板 #333、固定点 #334）: 173 節の会話を、114 節の開いている問いの板（run150）にそのまま読ませ、
答え待ちのやり取りを既存の部品が引き継げるかを見る（175 節、公開の 1 問診断）。

部品: `i49zzzzz_writer_reference` の `utterances`（発話を切る）と `board_run`（板）。中身は替えない。版は BOARDS の 3 つ。
入力 A: 行を位置の順に「／」で繋いだ一本の履歴を utterances で切る（部品の本来の入力の形）。
入力 B: 1 行を 1 発話として、行ごとに utterances で切る（時点を読むため）。
候補（作業の名前）は、資料に登録が有ればそれ、無ければ空。正解に合わせて補わない。係り受けは渡さない（候補が 2 つ並ぶ区間でしか使わない）。
時点 t の板: board_run は最後の発話を答えとして扱い、板はそれより前で作るので、1..t の後に空の発話を 1 つ足して渡す。
文は研究担当の物で、リポジトリには入れない（位置と数だけ）。乱数なし。読み出しだけ。
"""
from __future__ import annotations

import i49zzzzz_writer_reference as W

BOARDS = W.BOARDS
EMPTY = ("", "", [])


def as_one(mat):
    """入力 A: 一本の履歴を部品で切った発話の数と、話し手の印。"""
    us = W.utterances("／".join(mat["行"][k] for k in sorted(mat["行"], key=int)))
    return dict(発話の数=len(us), 話し手=[w for w, _ in us])


def per_row(mat):
    """入力 B: 行ごとに部品で切る。→ [(行, 印, 中身, [])]。1 行が 2 発話以上に切れたら、そのまま並べる。"""
    out = []
    for k in sorted(mat["行"], key=int):
        for w, t in W.utterances(mat["行"][k]):
            out.append((k, w, t, []))
    return out


def _q(q, rows):
    return dict(誰=q["誰"], 候補=list(q["候補"]), 行=rows[q["k"] - 1], 閉=q["閉"])


def held(rows, cands, t, use_q, tie):
    """1..t を読んだ後の板。→ dict(開いた=[問い], 残り=[問い])。"""
    us = [(w, x, tk) for _, w, x, tk in rows[:t]] + [EMPTY]
    b = W.board_run(dict(発話=us, 候補=list(cands)), use_q, tie)
    ids = [r[0] for r in rows[:t]]
    return dict(開いた=[_q(q, ids) for q in b["開いた"]], 残り=[_q(q, ids) for q in b["残り"]])


def given(rows, cands, use_q, tie):
    """全部を渡した時の出力。"""
    us = [(w, x, tk) for _, w, x, tk in rows]
    b = W.board_run(dict(発話=us, 候補=list(cands)), use_q, tie)
    ids = [r[0] for r in rows]
    return dict(対象=b["対象"], 問いの行=ids[b["k"] - 1] if b["k"] else None, 絞り=b["絞り"],
                開いた=[_q(q, ids) for q in b["開いた"]], 残り=[_q(q, ids) for q in b["残り"]])


def missing(mat, rows):
    """部品が要るのに資料から取れない入力（数えるだけ。補わない）。"""
    out = []
    if not mat.get("候補"):
        out.append("候補（作業の名前）")
    if not any(w for _, w, _, _ in rows):
        out.append("話し手の印（印：の形）")
    return out


def measure(mat):
    rows = per_row(mat)
    cands = list(mat.get("候補", []))
    pos = {r[0]: i + 1 for i, r in enumerate(rows)}
    out = {}
    for name, kw in BOARDS.items():
        out[name] = dict(時点={t: held(rows, cands, pos[t], **kw) for t in mat["時点"]},
                         全部を渡した時=given(rows, cands, **kw))
    return dict(入力A=as_one(mat), 入力B_話し手=[w for _, w, _, _ in rows], 候補=cands,
                不足する入力=missing(mat, rows), 版=list(BOARDS), 結果=out)


if __name__ == "__main__":
    import json
    import sys
    mat = json.load(open(sys.argv[1], encoding="utf-8"))
    print(json.dumps(measure(mat), ensure_ascii=False, indent=1))
