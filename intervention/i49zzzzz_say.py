"""文で答える v0.1（責任者 12/09 の 5 の小さい試し。問いの入口の回答を 1 つの文に組む）。

過去の部品の組み直し:
  形 = 76 節の Former（intervention/i49zzy_form.py）。組み方は 81 節と同じ（混ぜる、κ = 3）。材料が要る（数え直して作る）。
  丁寧 = 73 節の比べ役「前の行の丁寧の印に合わせる」。前の行 = 問いの文。印は i49_situation の tail_of・marks（既存のまま）。
  雛形 = 81 節の line_of と同じ作り方で、席だけ違う 1 つ「物 は 場所 に 動詞の形。」。動詞は「ある」1 つ。
組むのは、場所の回答（回答の出所が 物の場所の読み出し か 思考の波の読み）だけ。保留・肯否・担い手は組まない（未接続と書いて返す）。
回答の中身は変えない（入口の回答の場所をそのまま席に置く）。物は問いの物の 1 つ目。
手で置いた値: 雛形 FRAME、動詞 VERB、κ = KAPPA、丁寧の印の名 POLITE。
v0.2 で足した手置き: 割れの雛形 FRAME_SPLIT・SPLIT_EACH・SPLIT_JOIN、返事の語 YES・NO と雛形 FRAME_YN、否定の印の名 NEG。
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


# ---- v0.2: 保留・肯否・辿った先も文にする（責任者 12/09「それらも入れてほしい」。5 の続き）----
VERSION2 = "文で答える v0.2"
NEG = "否定"
FRAME_SPLIT = "%sは、%sが%s。"          # 物 / 候補を並べた句 / 動詞の形
SPLIT_EACH, SPLIT_JOIN = "%sという報告", "と"
YES, NO, FRAME_YN = "はい", "いいえ", "%s、%s。"


def _form(former, lem, marks):
    return former.build(lem, tuple(marks), fix=("混ぜる", KAPPA, False))


def say2(answer, question, former):
    """v0.2。v0.1 に足す: 割れた保留 → 候補を並べた 1 文。肯定・否定 → 返事の語＋問いの述語の形。辿りの段 → 段ごとに 1 文を続ける。
    どの文も雛形に入口の出力を置くだけで、回答の中身は変えない。形は v0.1 と同じ部品。組めない物は未接続と書く。"""
    out = dict(say(answer, question, former), 版=VERSION2)
    if former is None:
        return out
    marks = (POLITE,) if out["丁寧"] else ()
    items = (answer.get("物の場所") or {}).get("問いの物") or []
    if out["文"] is not None:
        more = [FRAME % (h["物"], h["場所"], out["動詞の形"]) if h["場所"] is not None else
                FRAME_SPLIT % (h["物"], SPLIT_JOIN.join(SPLIT_EACH % c["場所"] for c in h["候補"]), out["動詞の形"])
                for h in answer.get("辿り") or []]
        return dict(out, 文="".join([out["文"]] + more), 辿りの文=len(more))
    if answer["回答"] == F.S.HOLD and answer.get("保留の内訳") and items:
        form = _form(former, VERB, marks)
        if form is None:
            return dict(out, 組まない理由="形を組めなかった")
        return dict(out, 文=FRAME_SPLIT % (items[0], SPLIT_JOIN.join(SPLIT_EACH % c["場所"] for c in answer["保留の内訳"]), form), 動詞の形=form,
                    組まない理由=None)
    if answer["回答"] in ("肯定", "否定") and answer["肯否の照合"]["問いの述語"]:
        lem = answer["肯否の照合"]["問いの述語"][0]["原形"]
        form = _form(former, lem, marks + ((NEG,) if answer["回答"] == "否定" else ()))
        if form is None:
            return dict(out, 組まない理由="形を組めなかった")
        return dict(out, 文=FRAME_YN % (YES if answer["回答"] == "肯定" else NO, form), 動詞の形=form, 組まない理由=None)
    return out
