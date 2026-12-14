"""役の経験 v0.2（研究担当 #1057・#1059、測る側の claude）。時の欄の句に、時か場所かの確認の出典を横に並べるだけ。

役は決めない（候補の並びは時の欄のまま）。答えにも使わない。しきい値は置かない。
確認: 問いと、その返事の組を 1 つ受け取る。
  問いの種類  問いの語の並びに「いつ」が在れば 時、「どこ」が在れば 場所（手で置いた 2 語。両方・どちらも無ければ数えない）。
  確認する句  返事を時の欄で読み、問いの種類を候補に含む句。1 つだけなら、その句を確認する。
              2 つ以上なら、どれが裏付けられたか分からないので「未確定」として記録し、数えない。
  単位        句の頭の見出し語と、数を含むか（形の単位）。比べ役として、句の全文（全文の単位）でも数える。
              v0.2: 診断用の比べ役として、頭の見出し語だけ（頭だけの単位）でも数える（研究担当 #1065）。
  出典        確認の番号（呼んだ順）と、問い・返事の本文。
  重なり      同じ問いと同じ返事の組（本文が同じ）は 1 件として数える（同じ記録の再生）。
読む: 時の欄の句 1 つ → 形の単位と全文の単位それぞれの、時の確認・場所の確認の出典と、未学習か。
手で置いた値: 問いの語 2 つ（いつ・どこ）、単位の作り方 3 通り、同じ組を 1 件にする事。
"""
from __future__ import annotations

import i49_time_slot as TS

VERSION = "役の経験 v0.2"
ASK = {"いつ": "時", "どこ": "場所"}


def kind(q_toks):
    ks = {ASK[t[1]] for t in q_toks if t[1] in ASK}
    return ks.pop() if len(ks) == 1 else None


def unit(slot):
    return (slot["頭"], "数" in slot["形の合図"])


class RoleExp:
    def __init__(self):
        self.form, self.full, self.head, self.seen, self.log, self.n = {}, {}, {}, set(), [], 0

    def confirm(self, q_text, q_toks, a_text, a_toks):
        self.n += 1
        k = kind(q_toks)
        rec = dict(番号=self.n, 問い=q_text, 返事=a_text, 種類=k)
        if k is None:
            self.log.append(dict(rec, 結果="問いの種類なし"))
            return self.log[-1]
        if (q_text, a_text) in self.seen:
            self.log.append(dict(rec, 結果="同じ組（数えない）"))
            return self.log[-1]
        self.seen.add((q_text, a_text))
        slots = [s for s in TS.read_line("返事", a_toks)["欄"] if k in s["候補"]]
        if len(slots) != 1:
            self.log.append(dict(rec, 結果="未確定" if slots else "句なし", 句=[s["句"] for s in slots]))
            return self.log[-1]
        s = slots[0]
        src = dict(番号=self.n, 問い=q_text, 返事=a_text)
        self.form.setdefault(unit(s), {"時": [], "場所": []})[k].append(src)
        self.full.setdefault(s["句"], {"時": [], "場所": []})[k].append(src)
        self.head.setdefault(s["頭"], {"時": [], "場所": []})[k].append(src)
        self.log.append(dict(rec, 結果="確認", 句=[s["句"]], 単位=list(unit(s))))
        return self.log[-1]

    def read(self, slot):
        f = self.form.get(unit(slot), {"時": [], "場所": []})
        w = self.full.get(slot["句"], {"時": [], "場所": []})
        h = self.head.get(slot["頭"], {"時": [], "場所": []})
        return dict(版=VERSION, 句=slot["句"], 候補=slot["候補"], 形の単位=list(unit(slot)),
                    形=dict(時=[x["番号"] for x in f["時"]], 場所=[x["番号"] for x in f["場所"]]),
                    全文=dict(時=[x["番号"] for x in w["時"]], 場所=[x["番号"] for x in w["場所"]]),
                    頭だけ=dict(時=[x["番号"] for x in h["時"]], 場所=[x["番号"] for x in h["場所"]]),
                    未学習=not (f["時"] or f["場所"]))
