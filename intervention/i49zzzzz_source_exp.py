"""出どころの経験 v0.1（責任者 12/09 の 6「経験を次の判断に使う」の小さい試し）。

過去の部品の組み直し（130〜132 節）:
  131 節: 変更をすぐ成功と数えず、後で届く独立の観測で 支持 / 反証 を決める。届かなければ未確認のままで、経験に足さない。
  132 節: 支持・反証は出典付きで保存し、取り消せる。競合した時と経験が無い時は、経験に従わない。
入口への当て方:
  報告が割れて保留した時、その物の候補と出どころを「未確認」として控える（note）。
  後で同じ物の問いが、思考の波の読みで回答に変わったら（settle）、控えた出どころのうち、回答の場所を言っていた人に 支持、
  別の場所を言っていた人に 反証 を 1 件ずつ足す。出典 = 物・保留した刻み・決着した刻み・決着の根拠の行。回答に変わらなければ足さない。
  次に別の物で割れて保留した時（lean）、候補ごとに出どころの 支持・反証 を並べ、支持 > 反証 の出どころを持つ候補がちょうど 1 つで、
  ほかの候補にそういう出どころが無い時だけ「経験からの候補」として出す。競合・経験なしは None。
回答は変えない（保留は保留のまま。経験からの候補は別の欄。採点で解答成功に数えない）。出どころ不明の報告は経験に使わない。
分かっている弱さ（130・131 節と同じ形）: 多い側に居た事を「支持」と数える（多い側が誤りでも支持に成る）。経験の単位は話者の名だけで、物や用件を見ない。
手で置いた値: 経験の単位 = 話者の名、lean の決まり（支持 > 反証 の出どころを持つ候補がちょうど 1 つ）。しきい値・係数は無い。
"""
from __future__ import annotations

import i49zzzzz_probe as P
import i49zzzzz_situation_front as F

VERSION = "出どころの経験 v0.1"
UNKNOWN = "不明"
PT_NOTE, PT_SETTLE, PT_LEAN = "経験.控える", "経験.決着", "経験.読み"


def new():
    return dict(未確認=[], 経験=[])


def _item(answer):
    return answer["物の場所"]["問いの物"][0]


def note(exp, answer):
    """割れた保留を未確認として控える。同じ物を控え済みなら足さない。→ 新しい経験。"""
    if answer["回答"] != F.S.HOLD or answer["保留の理由"] != F.SPLIT_WHY:
        P.mark(PT_NOTE, "控えない: 割れた保留でない")
        return exp
    if any(p["物"] == _item(answer) for p in exp["未確認"]):
        P.mark(PT_NOTE, "控えない: 同じ物を控え済み")
        return exp
    P.mark(PT_NOTE, "控えた", 物=_item(answer), 候補の数=len(answer["保留の内訳"]))
    cands = {c["場所"]: [s for s in c["出どころ"] if s != UNKNOWN] for c in answer["保留の内訳"]}
    return dict(exp, 未確認=exp["未確認"] + [dict(物=_item(answer), 刻み=answer["刻み"], 候補=cands)])


def settle(exp, answer):
    """同じ物の問いが思考の波の読みで回答に変わっていたら、控えを経験にする。→ 新しい経験。"""
    if answer["回答の出所"] != F.FROM_THINK:
        P.mark(PT_SETTLE, "決着なし: 思考の波の回答でない", 控えの数=len(exp["未確認"]))
        return exp
    hit = [p for p in exp["未確認"] if p["物"] == _item(answer)]
    if not hit:
        P.mark(PT_SETTLE, "決着なし: その物の控えが無い", 控えの数=len(exp["未確認"]))
        return exp
    p, add = hit[0], []
    for place, srcs in p["候補"].items():
        for s in srcs:
            add.append(dict(出どころ=s, 結果="支持" if place == answer["回答"] else "反証",
                            出典=dict(物=p["物"], 言った場所=place, 保留した刻み=p["刻み"], 決着した刻み=answer["刻み"], 決着の根拠=answer["根拠"])))
    P.mark(PT_SETTLE, "決着した", 物=p["物"], 支持=sum(e["結果"] == "支持" for e in add), 反証=sum(e["結果"] == "反証" for e in add))
    return dict(未確認=[x for x in exp["未確認"] if x is not p], 経験=exp["経験"] + add)


def undo(exp, item):
    """その物から作った経験を取り消す（出典で辿る）。→ 新しい経験。"""
    return dict(exp, 経験=[e for e in exp["経験"] if e["出典"]["物"] != item])


def count(exp, source):
    hit = [e["結果"] for e in exp["経験"] if e["出どころ"] == source]
    return dict(支持=hit.count("支持"), 反証=hit.count("反証"))


def lean(exp, answer):
    """割れた保留に、経験を並べる。→ {候補ごと, 経験からの候補, 理由} か None（割れた保留でない時）。回答は変えない。"""
    if answer["回答"] != F.S.HOLD or answer["保留の理由"] != F.SPLIT_WHY:
        return None
    rows = [dict(場所=c["場所"], 出どころ={s: count(exp, s) for s in c["出どころ"] if s != UNKNOWN}) for c in answer["保留の内訳"]]
    good = [r["場所"] for r in rows if any(v["支持"] > v["反証"] for v in r["出どころ"].values())]
    known = any(v["支持"] + v["反証"] for r in rows for v in r["出どころ"].values())
    why = "経験なし" if not known else "競合" if len(good) > 1 else "支持の多い出どころが無い" if not good else None
    P.mark(PT_LEAN, "候補なし: " + why if why else "候補あり", 候補ごと=rows)
    return dict(版=VERSION, 候補ごと=rows, 経験からの候補=good[0] if len(good) == 1 else None, 理由=why)
