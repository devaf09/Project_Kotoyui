"""文で答える v0.1（責任者 12/09 の 5 の小さい試し。問いの入口の回答を 1 つの文に組む）。

過去の部品の組み直し:
  形 = 76 節の Former（intervention/i49zzy_form.py）。組み方は 81 節と同じ（混ぜる、κ = 3）。材料が要る（数え直して作る）。
  丁寧 = 73 節の比べ役「前の行の丁寧の印に合わせる」。前の行 = 問いの文。印は i49_situation の tail_of・marks（既存のまま）。
  雛形 = 81 節の line_of と同じ作り方で、席だけ違う 1 つ「物 は 場所 に 動詞の形。」。動詞は「ある」1 つ。
組むのは、場所の回答（回答の出所が 物の場所の読み出し か 思考の波の読み）だけ。保留・肯否・担い手は組まない（未接続と書いて返す）。
回答の中身は変えない（入口の回答の場所をそのまま席に置く）。物は問いの物の 1 つ目。
手で置いた値: 雛形 FRAME、動詞 VERB、κ = KAPPA、丁寧の印の名 POLITE。
"""
from __future__ import annotations

import i49_situation as SIT
import i49zzzzz_situation_front as F

VERSION = "文で答える v0.1"
FRAME, VERB, KAPPA, POLITE = "%sは%sに%s。", "ある", 3.0, "丁寧"
PLACE = (F.FROM_WHERE, F.FROM_THINK)


def say(answer, question, former):
    """入口の回答 1 件 → {文, 丁寧, 問いの終わり, 動詞の形, 組まない理由}。former = Former か None。"""
    tail = SIT.tail_of(question.rstrip("？?。"))
    polite = SIT.marks(tail)[POLITE]
    out = dict(版=VERSION, 文=None, 丁寧=polite, 問いの終わり=tail, 動詞の形=None, 組まない理由=None)
    if answer["回答の出所"] not in PLACE:
        return dict(out, 組まない理由="未接続（場所の回答ではない: %s）" % (answer["回答の出所"] or answer["回答"]))
    if former is None:
        return dict(out, 組まない理由="未接続（形の材料が無い）")
    form = former.build(VERB, (POLITE,) if polite else (), fix=("混ぜる", KAPPA, False))
    if form is None:
        return dict(out, 組まない理由="形を組めなかった")
    return dict(out, 文=FRAME % (answer["物の場所"]["問いの物"][0], answer["回答"], form), 動詞の形=form)
